import copy
import json
import math
from pathlib import Path
import sys
import numpy as np
import pytest

import os
if not os.environ.get("OECHECK_TEST_INSTALLED"):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from hallcheck import model, assess_record
from hallcheck._report import validate_report
from hallcheck.cli import main

def sample():
    return {"schema_version":"0.2.0","record_id":"paper-point",
            "source":{"doi":"10.1126/sciadv.aej6501","location":"main-text reported RH","type":"reported_point"},
            "measurement":{"technique":"hall"},
            "hall":{"RH_m3_C":5.32e-9,"dRH_m3_C":1.5e-10,"sigma_S_cm":300},
            "analysis_options":{"material_preset":"PBTTT","carrier_type":"hole",
                                "transport_regime":"near_metallic","band_model":"q1d_single_band"}}

@pytest.mark.parametrize("rh", [float("nan"),float("inf"),float("-inf"),True,"invalid"])
def test_nonfinite_hall_never_passes(rh):
    r=sample(); r["hall"]["RH_m3_C"]=rh
    result=assess_record(r)
    assert result["verdict"]=="INVALID DATA"
    assert result["corrected"] is None
    json.dumps(result,allow_nan=False)

def test_zero_hall_has_finite_model_result():
    r=sample(); r["hall"]["RH_m3_C"]=0
    result=assess_record(r)
    assert result["extracted"]["n_conv_cm3"] is None
    assert result["corrected"]["value"]==pytest.approx(model.site_density(13.5,3.7,20.2)/1e6)
    json.dumps(result,allow_nan=False)

def test_zero_limit_uncertainty_does_not_diverge():
    nr=model.site_density(13.5,3.7,20.2)
    C=model.C_const(nr)
    assert model.dn_dRH(0,nr)==pytest.approx(1/(model.E_CHARGE*C*C))
    assert model.dn_dRH(0,nr)*1e-10/nr==pytest.approx(.00643552197587594)
    assert model.RH_from_n(nr,nr)==0

def test_negative_uncertainty_rejected():
    r=sample();r["hall"]["dRH_m3_C"]=-1
    assert assess_record(r)["verdict"]=="INVALID DATA"

def test_electron_convention_is_not_automatic_failure():
    r=sample();r["hall"]["RH_m3_C"]*=-1
    r["analysis_options"]["carrier_type"]="electron"
    result=assess_record(r)
    assert result["corrected"]["value"]==pytest.approx(assess_record(sample())["corrected"]["value"])
    assert result["verdict"]=="CAUTION"

def test_unjustified_branch_not_recommended():
    r=sample();r["hall"]["RH_m3_C"]=-5e-10
    report=assess_record(r)
    assert report["corrected"] is None
    assert all(not e["eligible"] for e in report["estimates"])
    r["analysis_options"]["allow_above_half"]=True
    assert assess_record(r)["corrected"] is not None

def test_no_automatic_model_applicability():
    r=sample();r["analysis_options"].pop("transport_regime")
    report=assess_record(r)
    assert report["verdict"]=="INSUFFICIENT DATA"
    assert report["corrected"] is None
    assert all(not e["eligible"] for e in report["estimates"])
    r["analysis_options"]["transport_regime"]="hopping"
    assert assess_record(r)["verdict"]=="NOT APPLICABLE"

def test_no_input_mutation_and_stable_rule_ids():
    r=sample();old=copy.deepcopy(r)
    a=assess_record(r)
    assert r==old
    r["hall"]["RH_m3_C"]=1e-11
    b=assess_record(r)
    for report in (a,b):
        assert "hall.conventional_comparison" in [c["id"] for c in report["checks"]]
        validate_report(report)

def test_structure_uncertainty_matches_finite_difference():
    r=sample()
    r["hall"].update(structure_A={"a":13.5,"b":3.7,"c":20.2},
                     structure_uncertainty_A={"a":.1,"b":.02,"c":.1})
    result=assess_record(r)
    u=result["corrected"]["uncertainty"]
    nr=model.site_density(13.5,3.7,20.2)
    dr=nr*math.sqrt((.1/13.5)**2+(.02/3.7)**2+(.1/20.2)**2)
    step=nr*1e-6
    derivative=(model.n_q1d(5.32e-9,nr+step)-model.n_q1d(5.32e-9,nr-step))/(2*step)
    assert u["structure_component"]==pytest.approx(abs(derivative)*dr/1e6,rel=1e-5)
    assert u["standard_uncertainty"]>=u["RH_component"]

@pytest.mark.parametrize("h",[.2,.8,1.2])
def test_custom_geometry_2d_round_trip(h):
    abc=dict(a_A=13.5,b_A=7.4,c_A=20.2)
    nr=model.site_density(13.5,7.4,20.2)
    rh=model.RH_2D_numeric(h,.2,**abc)
    assert model.n_2d_inversion(rh,.2,nr,**abc)/nr==pytest.approx(h,abs=.003)

def test_2d_refuses_inconsistent_density_and_clipping():
    nr=model.site_density(13.5,3.7,20.2)
    with pytest.raises(ValueError): model.n_2d_inversion(1e-9,.2,nr,b_A=7.4)
    with pytest.raises(ValueError): model.n_2d_inversion(1e-3,.2,nr,h_grid=np.linspace(.2,.8,15))

def test_units_formatting():
    r=model.assess(5.32e-9,model.site_density(13.5,3.7,20.2))
    assert "5.320e-03 cm^3/C" in model.fmt_point(r,model.site_density(13.5,3.7,20.2))
    assert assess_record(sample())["corrected"]["unit"]=="cm^-3"

def test_cli_batch_isolates_invalid_row(tmp_path):
    src=tmp_path/"input.csv"
    src.write_text("label,RH\nbad,nan\ngood,5.32e-9\n")
    out=tmp_path/"out.csv"
    assert main(["batch",str(src),"--polymer","PBTTT","-o",str(out)])==1
    text=out.read_text(encoding="utf-8-sig")
    assert "INVALID DATA" in text and "good" in text

def test_cli_json_exact_output(tmp_path):
    src=tmp_path/"in.json";src.write_text(json.dumps(sample()))
    target=tmp_path/"out.json"
    assert main(["assess",str(src),"-o",str(target)])==0
    assert json.loads(target.read_text())["schema_version"]=="0.2.0"

def test_schema():
    from importlib.resources import files
    from jsonschema import Draft202012Validator
    schema=json.loads(files("hallcheck").joinpath("schemas/report.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    for r in [sample(),{},{"hall":{"RH_m3_C":float("nan")}}]:
        Draft202012Validator(schema).validate(assess_record(r))


def test_finish_invokes_report_envelope_validation(monkeypatch):
    from hallcheck import _report
    report = _report.report_for({"record_id": "validation-call"}, "hallcheck", "test", "test")
    called = []
    monkeypatch.setattr(_report, "validate_report", lambda result: called.append(result) or result)
    _report.finish(report)
    assert called and called[0]["record_id"] == "validation-call"
