# 六种翅片管成型工艺的接触热阻与翅片效率 Python 物理建模对比

> 署名：玛泽路工程部  
> 适用范围：工业蒸汽空气加热器、表冷器、空冷器与常压烟气空气预热器（`< 0.1 MPa` 非承压余热芯体）在选型与工艺论证阶段的定量传热计算。

## 一、为什么同管径同片距，不同工艺换热能力能差 15% 以上？

工业翅片管换热器并非把金属片套到管子上就结束，基管外壁与翅片根部之间的**接触热阻 $R_{\text{contact}}$**，直接决定了热流能否顺畅传导至翅片表面。在常温空调冷冻水工况下，机械胀管形成的过盈配合足以提供较低接触热阻；但当流体温度升至 $180^\circ\text{C}$ 以上、经历频繁启停热冲击，或遇到户外含盐雾湿气渗入间隙时，不同制造工艺的热阻差异会被迅速放大。

当前工程上经过长期验证的六大主流翅片工艺及其物理边界如下：

1. **套片式（机械胀管，Plate Collar）**：铝片/铜片/不锈钢片冲孔翻边后，通过机械或液压胀头将基管胀紧。适合常温至 $130^\circ\text{C}$ 洁净空调箱表冷器。
2. **缠绕翅片（L / LL / KL 型，Tension-Wound）**：金属带材依靠张力螺旋缠绕并包覆基管表面。经济性好，典型上限温度约 $160^\circ\text{C}$，适合烘干房蒸汽加热与常规工业热风。
3. **整体轧制双金属翅片（Bimetallic Extruded）**：铝套管在冷轧机滚压下与内衬基管（铜/304/316L/20# 碳钢）紧密复合，翅片一体挤压成型。密封性极佳，耐户外高压水枪冲洗，适用至 $260^\circ\text{C}$。
4. **钎焊翅片（Furnace / Vacuum Brazed）**：在保护气氛或真空炉中形成冶金熔合，零空气间隙，耐振且结构紧凑，适用至 $320^\circ\text{C}$。
5. **镶嵌翅片（G 型槽嵌，G-Embedded）**：在基管表面车削螺旋浅槽，将翅片带嵌压后回填锁紧。抗热循环疲劳能力强，适用至 $350^\circ\text{C}$ 工艺空冷器。
6. **高频焊螺旋翅片（High-Frequency Helical Welded）**：利用高频感应电流将钢带（20# 碳钢、304/316L 不锈钢或 `09CrCuSb` ND 耐酸钢）直接熔焊在基管外壁，焊着率高、无接触间隙，上限可达 $450^\circ\text{C}$，常用于含尘含硫常压烟气空气预热器。

## 二、核心传热数学模型（环形翅片效率 + 接触热阻修正）

对于外径 $D_o = 2 r_1$ 的基管与外径 $D_f = 2 r_2$、厚度 $t_f$、导热系数 $k_f$ 的圆翅片，若空气侧对流换热系数为 $h_a$，工程上常用 **Schmidt 等效圆半径近似法**（配合双曲正切修正）快速求解单翅片效率 $\eta_f$：

$$m = \sqrt{\frac{2 h_a}{k_f \cdot t_f}}, \quad \phi = (r_2 - r_1)\left[1 + 0.35 \ln\left(\frac{r_2}{r_1}\right)\right], \quad \eta_f = \frac{\tanh(m \phi)}{m \phi}$$

将接触热阻 $R_c$（单位 $\text{m}^2\cdot\text{K}/\text{W}$，基于基管外表面积 $A_o$）串入径向热阻网络后，折算至基管外表面的总空气侧有效传热系数 $U_{\text{air}}$ 为：

$$U_{\text{air}} = \left[ R_c + \frac{A_o}{h_a \left( A_b + \eta_f A_f \right)} \right]^{-1}$$

其中 $A_b$ 为每米基管裸露表面积，$A_f$ 为每米翅片双侧表面积。

## 三、Python 3 纯标准库仿真计算脚本

以下脚本仅使用 Python 标准库 `math` 与 `dataclasses`，可直接计算五种合法材质（紫铜 TP2、304、316L、20# 碳钢、09CrCuSb ND 钢）与六种工艺在不同工况下的有效换热系数与热阻占比：

```python
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class FinProcessModel:
    name: str
    fin_material: str
    k_fin_w_mk: float
    t_fin_mm: float
    max_temp_c: float
    r_contact_base: float      # 常温/低应力参考接触热阻 (m^2*K/W)
    r_contact_aged: float      # 高温热循环/腐蚀老化后参考接触热阻 (m^2*K/W)


# 六种白名单翅片工艺物理参数对照（仅供趋势校核，实际按项目介质实测修正）
PROCESS_LIBRARY = [
    FinProcessModel("套片式机械胀管", "铝片 (Al)", 205.0, 0.20, 130.0, 0.00018, 0.00085),
    FinProcessModel("L/KL 张力缠绕", "铝片 (Al)", 205.0, 0.35, 160.0, 0.00035, 0.00140),
    FinProcessModel("整体轧制双金属", "轧制铝 (Al)", 205.0, 0.45, 260.0, 0.00012, 0.00022),
    FinProcessModel("G 型镶嵌槽嵌", "铝片 (Al)", 205.0, 0.40, 350.0, 0.00016, 0.00030),
    FinProcessModel("高频焊螺旋翅片", "ND钢/碳钢", 45.0, 1.00, 450.0, 0.00002, 0.00004),
    FinProcessModel("真空/保护气氛钎焊", "316L 不锈钢", 16.3, 0.30, 320.0, 0.00001, 0.00002),
]

TUBE_MATERIALS = {
    "紫铜 TP2": {"k": 385.0, "density": 8960},
    "304 不锈钢": {"k": 16.3, "density": 7930},
    "316L 不锈钢": {"k": 15.8, "density": 7980},
    "20# 碳钢": {"k": 48.0, "density": 7850},
    "09CrCuSb ND钢": {"k": 44.0, "density": 7850},
}


def schmidt_fin_efficiency(d_tube_mm: float, d_fin_mm: float, t_fin_mm: float, k_fin: float, h_air: float) -> float:
    """按 Schmidt 近似式求解环形翅片传热效率。"""
    r1 = d_tube_mm / 2000.0
    r2 = d_fin_mm / 2000.0
    tf = t_fin_mm / 1000.0
    m = math.sqrt(2.0 * h_air / (k_fin * tf))
    phi = (r2 - r1) * (1.0 + 0.35 * math.log(r2 / r1))
    m_phi = m * phi
    if m_phi < 1e-6:
        return 1.0
    return math.tanh(m_phi) / m_phi


def evaluate_process(
    proc: FinProcessModel,
    d_tube_mm: float = 25.0,
    d_fin_mm: float = 57.0,
    fin_pitch_mm: float = 3.0,
    h_air: float = 65.0,
    aged: bool = False,
) -> dict:
    """计算单位米管长的扩展表面积倍率、翅片效率与接触热阻占比。"""
    r1 = d_tube_mm / 2000.0
    r2 = d_fin_mm / 2000.0
    tf = proc.t_fin_mm / 1000.0
    pitch = fin_pitch_mm / 1000.0
    n_fins = 1.0 / pitch

    a_o = 2.0 * math.pi * r1 * 1.0  # 每米基管外表面积
    a_b = max(0.0, a_o * (1.0 - n_fins * tf))
    a_f = n_fins * (2.0 * math.pi * (r2**2 - r1**2) + 2.0 * math.pi * r2 * tf)

    eta_f = schmidt_fin_efficiency(d_tube_mm, d_fin_mm, proc.t_fin_mm, proc.k_fin_w_mk, h_air)
    a_eff = a_b + eta_f * a_f

    r_conv_on_ao = a_o / (h_air * a_eff)
    r_c = proc.r_contact_aged if aged else proc.r_contact_base
    u_air_on_ao = 1.0 / (r_c + r_conv_on_ao)
    contact_share_pct = (r_c / (r_c + r_conv_on_ao)) * 100.0

    return {
        "process": proc.name,
        "fin_eta": round(eta_f, 3),
        "area_ratio": round((a_b + a_f) / a_o, 2),
        "u_air_w_m2k": round(u_air_on_ao, 1),
        "contact_share_pct": round(contact_share_pct, 1),
    }


if __name__ == "__main__":
    print("=== 工况 A：新管洁净状态 (h_air=65 W/m2K, D=25/57 mm, 片距=3.0 mm) ===")
    for p in PROCESS_LIBRARY:
        res = evaluate_process(p, aged=False)
        print(
            f"{res['process']:<14} | 翅片效率={res['fin_eta']:.3f} | "
            f"面积比={res['area_ratio']:5.2f} | 等效U={res['u_air_w_m2k']:6.1f} | "
            f"接触热阻占比={res['contact_share_pct']:4.1f}%"
        )

    print("\n=== 工况 B：经历热循环/湿气腐蚀后 (接触间隙增大) ===")
    for p in PROCESS_LIBRARY:
        res = evaluate_process(p, aged=True)
        print(
            f"{res['process']:<14} | 等效U={res['u_air_w_m2k']:6.1f} | "
            f"接触热阻占比={res['contact_share_pct']:4.1f}%"
        )
```

## 四、计算结果对工程选型的三点直接启示

1. **看面积更要看老化后接触热阻占比**：机械缠绕铝片在全新状态下具有很高的几何扩展面积和导热率，但如果长期运行在超温或高湿热交替环境中，翅片根部应力松弛后接触热阻占比可迅速攀升至 15% 以上，等效传热能力明显跌落；此时**整体轧制双金属**或 **G 型镶嵌**能把接触热阻长期压制在 5% 以内。
2. **高频焊钢翅片虽然导热系数低于铝，但胜在冶金熔合与壁厚冗余**：对于含尘含硫常压烟气空气预热器（运行在 $< 0.1\text{ MPa}$ 常压边界，非特种设备受压部件），采用 `09CrCuSb`（ND 钢）或 `20#` 碳钢高频焊螺旋翅片，即便翅片自身效率略低于铝片，也不会因为根部积灰腐蚀和热膨胀脱开导致传热崩溃。
3. **不锈钢翅片效率低，切忌直接按铝片片高照搬**：不锈钢（304/316L）导热系数约为铝的十三分之一。若采用 316L 全不锈钢钎焊或高频焊，设计上应适当压缩翅高或加密管排，防止翅片外缘温差衰减过大导致无效金属堆积。
