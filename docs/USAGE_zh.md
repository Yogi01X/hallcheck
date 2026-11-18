# Q1D Hall 模型工具：高掺杂导电聚合物 Hall 数据的重新提取与文献可靠性校验

基于 Ma, Ren, Fan, Hoek & Sirringhaus, *Sci. Adv.* **12**, eaej6501 (2026)
(DOI: 10.1126/sciadv.aej6501) 提出的准一维（Q1D）紧束缚 Hall 模型实现的
开箱即用工具。用途：给定文献或实验测得的 Hall 系数 $R_H$（可选电导率 $\sigma$
和材料结构参数），自动完成：

1. **Q1D 反演**：$R_H \rightarrow n$（载流子密度）、$\mu = \sigma/(nq)$（迁移率）；
2. **与传统公式对比**：$n_{\rm conv} = 1/(qR_H)$ 的高估倍数 $\tan(x)/x$；
3. **可靠性标志**（OK / NOTE / WARN / FAIL）：判断是否越过"1 电荷/单体"
   物理上限、是否接近半填充导致反演病态、是否已变号等；
4. **2D 数值交叉检验**：对任意各向异性 $t_y/t_x$ 精确求解二维紧束缚模型，
   检验 Q1D 解析反演的误差（即使各向同性也 < 20%）。

## 模型公式（论文 Eq. 1–4）

$$\epsilon(k_x,k_y) = -2t_x\cos(k_x a) - 2t_y\cos(k_y b), \qquad t_x \gg t_y$$

$$R_H = \frac{1}{nq}\,f, \qquad f = \frac{k_F a}{\tan(k_F a)}, \qquad
k_F = \frac{\pi b c}{2}\,n_{3D}$$

定义位点密度 $n_{\rm ref} = 1/(abc)$（每单体 1 电荷），$x = k_F a$，则
$n_{3D} = \frac{2n_{\rm ref}}{\pi}x$，代入得只含 $x$ 的方程
$R_H = \frac{\pi}{2 n_{\rm ref} q \tan x}$，反演：

$$x = \arctan\!\left(\frac{\pi}{2 n_{\rm ref} q R_H}\right)
\;(+\pi\ \text{若}\ R_H<0), \qquad
n = \frac{2n_{\rm ref}}{\pi}\,x, \qquad
\mu = \frac{\sigma}{nq}$$

极限行为：$x\to 0$ 退化为传统公式；$x \to \pi/2$（半填充 = 1 电荷/单体）
$R_H \to 0$ 并变号；不确定度传播 $|dn/dR_H| = 1/[q(R_H^2 + C^2)]$，
$C = \pi/(2n_{\rm ref}q)$。

## 安装与运行

只需 Python + NumPy（绘图需 Matplotlib）。Windows 控制台中文输出建议：

```powershell
$env:PYTHONIOENCODING="utf-8"
```

### 1. 自检（复现论文数值，约 1 分钟）

```powershell
python q1d_hall.py check
```

10 项测试：位点密度 9.91×10²⁰ cm⁻³、低填充极限、正逆变换往返、半填充变号、
论文实测点（$R_H=5.32\times10^{-9}$ m³/C → $n=6.80\times10^{20}$ cm⁻³）、
饱和行为（→ 9.64×10²⁰ cm⁻³ = 论文 M1⊥ 饱和值）、2D 数值模型回归 Q1D
（偏差 0.00%）、自由电子 Drude 极限、各向同性 2D 反演偏差 <20%（论文
Suppl. Disc. 3 结论）、不确定度公式、高估倍数恒等式。

### 2. 分析单个数据点

```powershell
python q1d_hall.py analyze --Rh 5.32e-9 --dRh 1.5e-10 --sigma 300 --polymer PBTTT
python q1d_hall.py analyze --Rh 2.0e-9 --a 13.5 --b 3.7 --c 20.2   # 自定义结构
python q1d_hall.py analyze --Rh 2.0e-9 --nmax 9.91e20              # 直接给位点密度 (cm^-3)
python q1d_hall.py analyze --Rh 5.32e-9 --polymer PBTTT --check2d --ratio 0.2  # 2D 交叉检验
```

- $R_H$ 单位 m³/C（文献常用 cm³/C 时 ×10⁻⁶ 换算）；$\sigma$ 单位 S/cm；
  $a,b,c$ 单位 Å（$a$ = 主链方向单体长度，$b$ = π–π 堆积间距，$c$ = 片晶
  间距，均可由 GIWAXS/晶体结构获得）。
- 负 $R_H$ 用等号形式传入：`--Rh=-5e-10`。

### 3. 批量校验文献数据（CSV）

```powershell
python q1d_hall.py batch input.csv --polymer PBTTT -o report.csv
```

输入列：`label, RH, [dRH], [sigma], [a], [b], [c]`（每行可用自己的 a,b,c
覆盖默认材料）。输出每点的 $n_{\rm conv}$、$n_{\rm Q1D}$、电荷/单体数、
高估倍数、两种迁移率、判定（OK/WARN/FAIL）与标志说明。
示例见 `demo_literature.csv` / `demo_literature_out.csv`。

### 4. 绘制诊断曲线（复现论文 fig. S14 + 误差因子图）

```powershell
python q1d_hall.py curve --polymer PBTTT -o q1d_curve.png
```

## 适用范围与注意事项

- **适用**：高掺杂、（近）金属性导电聚合物的 Hall 数据重提取；链取向无规的
  旋涂膜同样适用（各向同性极限下 $n$ 偏差 <20%，远优于传统公式 >1000%
  的误差）；电化学掺杂、化学掺杂、自掺杂体系均已验证（论文 Fig. 4）。
- **慎用/不适用**： hopping 主导、电导强热激活的体系（如低掺杂 P3HT，论文
  明确指出是模型边界）；多带或双极复合传导；$R_H \approx 0$ 附近反演对
  $R_H$ 误差极度敏感（工具会给出 $dn$ 传播与 WARN）。
- 结构参数 $a,b,c$ 的不确定度会直接传入 $n_{\rm ref}$，建议连同 GIWAXS
  数据一起核对。
- 模型对 $R_H$ 不依赖弛豫时间假设（常数 $\tau$ 即可）；Seebeck 系数的
  符号则需要 $\tau \propto E^{1.5}$（电离杂质散射）才能正确描述——本工具
  不做 Seebeck 反演。

## 内置材料参数

| 材料 | a (Å) | b (Å) | c (Å) | n_ref (cm⁻³) | 来源 |
|---|---|---|---|---|---|
| PBTTT | 13.5 | 3.7 | 20.2 | 9.91×10²⁰ | 论文 ref 4, 20, 23 |

其它材料请用 `--a/--b/--c` 或 `--nmax` 传入。
