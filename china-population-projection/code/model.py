# -*- coding: utf-8 -*-
"""
中国人口预测模型：队列要素法（Leslie 矩阵）为主模型，
Logistic 模型与 GM(1,1) 模型为对照模型。
数据来源：国家统计局《中国统计年鉴》、第七次全国人口普查公报、
2024 年国民经济和社会发展统计公报。
"""
import json
import os
import numpy as np
import pandas as pd
from scipy.optimize import least_squares, brentq
from scipy.integrate import quad

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "data")
OUT_DIR = os.path.join(BASE, "output")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

# ----------------------------------------------------------------------
# 1. 原始数据（年末常住人口，单位：万人）
# ----------------------------------------------------------------------
YEARS = np.arange(1980, 2025)
TOTAL = np.array([
    98705, 100072, 101654, 103008, 104357, 105851, 107507, 109300, 111026,
    112704, 114333, 115823, 117171, 118517, 119850, 121121, 122389, 123626,
    124761, 125786, 126743, 127627, 128453, 129227, 129988, 130756, 131448,
    132129, 132802, 133450, 134091, 134735, 135404, 136072, 136782, 137462,
    138271, 139008, 139538, 140005, 141212, 141260, 141175, 140967, 140828
], dtype=float)

# 2000—2024 年出生人口与死亡人口（万人）
Y_BIRTH = np.arange(2000, 2025)
BIRTHS = np.array([
    1771, 1702, 1647, 1599, 1593, 1617, 1584, 1594, 1608, 1615, 1596, 1604,
    1635, 1640, 1687, 1655, 1786, 1723, 1523, 1465, 1200, 1062, 956, 902, 954
], dtype=float)
DEATHS = np.array([
    814, 818, 821, 825, 832, 849, 892, 913, 935, 943, 951, 960, 966, 972,
    977, 975, 977, 986, 993, 998, 997, 1014, 1041, 1110, 1093
], dtype=float)

# 城镇化率（%）
URBAN = {
    1980: 19.39, 1990: 26.41, 2000: 36.22, 2005: 42.99, 2010: 49.95,
    2015: 56.10, 2020: 63.89, 2021: 64.72, 2022: 65.22, 2023: 66.16,
    2024: 67.00
}

# 年龄结构（%），2024 年为 0—15 岁、16—59 岁、60 岁及以上口径
AGE_YEARS = [2000, 2005, 2010, 2015, 2020, 2021, 2022, 2023, 2024]
AGE_CHILD = [22.89, 20.27, 16.60, 16.52, 17.95, 17.47, 16.86, 16.36, 15.90]
AGE_WORK = [70.15, 72.04, 74.53, 73.01, 68.55, 68.34, 68.28, 68.26, 68.50]
AGE_OLD = [6.96, 7.69, 8.87, 10.47, 13.50, 14.19, 14.86, 15.38, 15.60]

# 总和生育率估计值
TFR_EST = {2000: 1.22, 2010: 1.18, 2020: 1.30,
           2021: 1.16, 2022: 1.09, 2023: 1.02, 2024: 1.08}

# 第七次全国人口普查（2020-11-01）分年龄人口
CENSUS_GROUPS = ["0-4", "5-9", "10-14", "15-19", "20-24", "25-29", "30-34",
                 "35-39", "40-44", "45-49", "50-54", "55-59", "60-64",
                 "65-69", "70-74", "75-79", "80-84", "85-89", "90-94",
                 "95-99", "100+"]
CENSUS_MALE = np.array([
    40969331, 47801758, 45606790, 39053343, 39675995, 48162270, 63871808,
    50932037, 47632694, 58191686, 61105470, 50816026, 36871125, 36337923,
    24162733, 14752433, 9157003, 4426091, 1367594, 271455, 35129
], dtype=float)
CENSUS_FEMALE = np.array([
    36914557, 42242298, 39649204, 33630797, 35265680, 43685062, 60273382,
    48080895, 45322636, 56033201, 60058826, 50584760, 36511813, 37667637,
    25427303, 16486416, 11225875, 6400439, 2285155, 548357, 83737
], dtype=float)

# 2020 年预期寿命（岁）
E0_MALE, E0_FEMALE = 75.37, 80.88
# 2020 年婴儿死亡率与 60 岁死亡率（用于标定 Siler 模型）
Q0_MALE, Q0_FEMALE = 0.0060, 0.0045
Q60_MALE, Q60_FEMALE = 0.0130, 0.0080


def build_table():
    """生成规范数据表。"""
    df = pd.DataFrame({"year": YEARS, "total": TOTAL})
    df["births"] = np.nan
    df["deaths"] = np.nan
    df.loc[df.year >= 2000, "births"] = BIRTHS
    df.loc[df.year >= 2000, "deaths"] = DEATHS
    df["natural_rate"] = (df.births - df.deaths) / df.total * 1000
    df["urban"] = df.year.map(URBAN)
    df.to_csv(os.path.join(DATA_DIR, "china_population_1980_2024.csv"),
              index=False, encoding="utf-8-sig")
    pd.DataFrame({"year": AGE_YEARS, "child": AGE_CHILD,
                  "work": AGE_WORK, "old": AGE_OLD}).to_csv(
        os.path.join(DATA_DIR, "age_structure_history.csv"),
        index=False, encoding="utf-8-sig")
    return df


# ----------------------------------------------------------------------
# 2. 生育与死亡模式
# ----------------------------------------------------------------------
FERT_AGES = np.arange(15, 50)


def fertility_weights(k=8.0, theta=1.60):
    """Gamma 型生育年龄分布，返回 15—49 岁单岁权重，和为 1。"""
    x = FERT_AGES - 15.0
    dens = x ** (k - 1) * np.exp(-x / theta)
    return dens / dens.sum()


def make_siler(a1, b1, a2, a3, b3):
    def lx(x):
        x = np.asarray(x, dtype=float)
        return np.exp(-a1 / b1 * (1 - np.exp(-b1 * x))
                      - a2 * x - a3 / b3 * (np.exp(b3 * x) - 1))
    return lx


def siler_e0(params, b1=0.85, b3=0.085):
    a1, a2, a3 = params
    lx = make_siler(a1, b1, a2, a3, b3)
    val, _ = quad(lambda x: float(lx(x)), 0, 120, limit=200)
    return val


def calibrate_siler(e0_target, q0_target, q60_target):
    """以 e0、q0、q60 三个目标标定 Siler 参数。"""
    b1, b3 = 0.85, 0.085

    def residual(logp):
        a1, a2, a3 = np.exp(logp)
        lx = make_siler(a1, b1, a2, a3, b3)
        e0 = quad(lambda x: float(lx(x)), 0, 120, limit=200)[0]
        q0 = 1 - float(lx(1.0))
        q60 = 1 - float(lx(61.0)) / float(lx(60.0))
        return np.array([(e0 - e0_target) / e0_target,
                         (q0 - q0_target) / q0_target,
                         (q60 - q60_target) / q60_target])

    res = least_squares(residual, np.log([0.008, 0.0005, 0.00005]),
                        bounds=(np.log([1e-6, 1e-6, 1e-8]),
                                np.log([0.2, 0.02, 0.01])),
                        xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=5000)
    a1, a2, a3 = np.exp(res.x)
    return dict(a1=a1, b1=b1, a2=a2, a3=a3, b3=b3,
                e0=siler_e0((a1, a2, a3), b1, b3),
                q0=1 - float(make_siler(a1, b1, a2, a3, b3)(1.0)))


def implied_e0(params, lam=1.0):
    """给定死亡率缩放因子，计算隐含预期寿命。"""
    a1, b1, a2, a3, b3 = (params["a1"], params["b1"], params["a2"],
                          params["a3"], params["b3"])
    lx = make_siler(lam * a1, b1, lam * a2, lam * a3, b3)
    return quad(lambda x: float(lx(x)), 0, 120, limit=200)[0]


def survival_ratios(params, lam=1.0):
    """由 Siler 模型计算 0—100 岁逐年生存率，lam 为死亡率缩放因子。"""
    a1, b1, a2, a3, b3 = (params["a1"], params["b1"], params["a2"],
                          params["a3"], params["b3"])
    lx = make_siler(lam * a1, b1, lam * a2, lam * a3, b3)
    p = np.zeros(101)
    for x in range(100):
        p[x] = float(lx(x + 1.0)) / float(lx(x))
    p[100] = 0.0
    return p


# ----------------------------------------------------------------------
# 3. 队列要素法（Leslie 矩阵）
# ----------------------------------------------------------------------
def split_census_to_single_age():
    """把七普 5 岁组人口按组内均匀分布拆分为 0—100 岁。"""
    male = np.zeros(101)
    female = np.zeros(101)
    for i, g in enumerate(CENSUS_GROUPS):
        lo = i * 5
        hi = min(lo + 5, 101)
        if g == "100+":
            male[100] += CENSUS_MALE[i]
            female[100] += CENSUS_FEMALE[i]
        else:
            male[lo:hi] = CENSUS_MALE[i] / 5.0
            female[lo:hi] = CENSUS_FEMALE[i] / 5.0
    return male, female


def initial_population():
    """以 2020 年末总人口为控制数，对七普年龄分布作比例调整。"""
    male, female = split_census_to_single_age()
    scale = TOTAL[YEARS == 2020][0] * 1e4 / (male.sum() + female.sum())
    return male * scale, female * scale, scale


def step_population(male, female, tfr, p_male, p_female, srb, w):
    """推进一年。male/female 为年初分年龄人口（人），返回年末人口。"""
    births = tfr * float(np.sum(w * female[FERT_AGES]))
    male_births = births * srb / (1.0 + srb)
    female_births = births / (1.0 + srb)
    # 出生后存活到年末（均匀出生假设下取 l0 与 l1 的平均）
    s_birth_m = (1.0 + p_male[0]) / 2.0
    s_birth_f = (1.0 + p_female[0]) / 2.0
    new_male = np.zeros(101)
    new_female = np.zeros(101)
    new_male[0] = male_births * s_birth_m
    new_female[0] = female_births * s_birth_f
    new_male[1:100] = male[:99] * p_male[:99]
    new_female[1:100] = female[:99] * p_female[:99]
    new_male[100] = male[99] * p_male[99] + male[100] * p_male[100]
    new_female[100] = female[99] * p_female[99] + female[100] * p_female[100]
    return new_male, new_female, births


def median_age(male, female):
    pop = male + female
    cum = np.cumsum(pop)
    return float(np.searchsorted(cum, pop.sum() / 2.0)) + 0.5


def project(male0, female0, tfr_path, mort_scale_path, srb_path, w,
            start_year=2025):
    """按年推进，返回各年年末人口与当年出生、死亡。"""
    male, female = male0.copy(), female0.copy()
    rows = []
    for t in range(len(tfr_path)):
        p_m = survival_ratios(PARAMS_M, mort_scale_path[t])
        p_f = survival_ratios(PARAMS_F, mort_scale_path[t])
        before = male.sum() + female.sum()
        nm, nf, births = step_population(male, female, tfr_path[t],
                                         p_m, p_f, srb_path[t], w)
        after = nm.sum() + nf.sum()
        a0_14 = (nm[:15].sum() + nf[:15].sum()) / 1e4
        a15_64 = (nm[15:65].sum() + nf[15:65].sum()) / 1e4
        a65 = (nm[65:].sum() + nf[65:].sum()) / 1e4
        rows.append(dict(year=start_year + t, total=after / 1e4,
                         births=births / 1e4,
                         deaths=(before + births - after) / 1e4,
                         male=nm.sum() / 1e4, female=nf.sum() / 1e4,
                         a0_14=a0_14, a15_64=a15_64, a65=a65,
                         a0_15=(nm[:16].sum() + nf[:16].sum()) / 1e4,
                         a16_59=(nm[16:60].sum() + nf[16:60].sum()) / 1e4,
                         a60=(nm[60:].sum() + nf[60:].sum()) / 1e4,
                         child_share=a0_14 / (after / 1e4) * 100,
                         work_share=a15_64 / (after / 1e4) * 100,
                         old_share=a65 / (after / 1e4) * 100,
                         dep_old=a65 / a15_64 * 100,
                         dep_child=a0_14 / a15_64 * 100,
                         dep_total=(a0_14 + a65) / a15_64 * 100,
                         median_age=median_age(nm, nf)))
        male, female = nm, nf
    return pd.DataFrame(rows), male, female


# ----------------------------------------------------------------------
# 4. Logistic 模型
# ----------------------------------------------------------------------
def logistic_curve(t, K, r, p0, t0=1980.0):
    return K / (1.0 + ((K - p0) / p0) * np.exp(-r * (t - t0)))


def fit_logistic():
    t = YEARS[YEARS <= 2019].astype(float)
    y = TOTAL[YEARS <= 2019]
    def res(p):
        K, r, p0 = p
        return logistic_curve(t, K, r, p0) - y
    out = least_squares(res, [145000, 0.035, 98705],
                        bounds=([130000, 0.005, 90000],
                                [180000, 0.12, 110000]),
                        max_nfev=10000)
    K, r, p0 = out.x
    fit = logistic_curve(t, K, r, p0)
    pred = logistic_curve(YEARS.astype(float), K, r, p0)
    return dict(K=K, r=r, p0=p0, fit=fit, pred=pred, years=t, y=y)


# ----------------------------------------------------------------------
# 5. GM(1,1) 模型
# ----------------------------------------------------------------------
def gm11(x0):
    x0 = np.asarray(x0, dtype=float)
    x1 = np.cumsum(x0)
    z1 = 0.5 * (x1[1:] + x1[:-1])
    B = np.column_stack([-z1, np.ones_like(z1)])
    ab = np.linalg.lstsq(B, x0[1:], rcond=None)[0]
    a, b = ab
    def predict(k):
        # k=0 对应原始序列起点，返回 x0 的拟合/预测
        x1p = (x0[0] - b / a) * np.exp(-a * k) + b / a
        return x1p
    n = len(x0)
    fitted = np.array([predict(0)] + [predict(k) - predict(k - 1)
                                      for k in range(1, n)])
    return dict(a=a, b=b, fitted=fitted, predict=predict)


# ----------------------------------------------------------------------
# 6. 评价指标
# ----------------------------------------------------------------------
def metrics(y, yhat):
    y = np.asarray(y, dtype=float)
    yhat = np.asarray(yhat, dtype=float)
    err = yhat - y
    mape = np.mean(np.abs(err / y)) * 100
    rmse = np.sqrt(np.mean(err ** 2))
    mae = np.mean(np.abs(err))
    ss_res = np.sum(err ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot
    return dict(MAPE=mape, RMSE=rmse, MAE=mae, R2=r2)


# ----------------------------------------------------------------------
# 7. 主流程
# ----------------------------------------------------------------------
PARAMS_M = None
PARAMS_F = None

def main():
    global PARAMS_M, PARAMS_F
    df = build_table()

    # 死亡模式标定
    PARAMS_M = calibrate_siler(E0_MALE, Q0_MALE, Q60_MALE)
    PARAMS_F = calibrate_siler(E0_FEMALE, Q0_FEMALE, Q60_FEMALE)

    w = fertility_weights()
    male0, female0, scale = initial_population()

    # 以 2020 年普查为基年；2021—2024 逐年反推 TFR，
    # 使模型出生人口与统计值一致（2020 年出生已包含在基年人口中）
    def run_calibration(lam):
        tfr_cal, rows = [], []
        male, female = male0.copy(), female0.copy()
        denom0 = float(np.sum(w * female[FERT_AGES]))
        tfr_cal.append(BIRTHS[Y_BIRTH == 2020][0] * 1e4 / denom0)
        rows.append(dict(year=2020, total=TOTAL[YEARS == 2020][0],
                         births=BIRTHS[Y_BIRTH == 2020][0],
                         deaths=DEATHS[Y_BIRTH == 2020][0],
                         a0_15=(male[:16].sum() + female[:16].sum()) / 1e4,
                         a16_59=(male[16:60].sum() + female[16:60].sum()) / 1e4,
                         a60=(male[60:].sum() + female[60:].sum()) / 1e4,
                         a65=(male[65:].sum() + female[65:].sum()) / 1e4))
        for t in range(2021, 2025):
            p_m = survival_ratios(PARAMS_M, lam)
            p_f = survival_ratios(PARAMS_F, lam)
            denom = float(np.sum(w * female[FERT_AGES]))
            tfr = BIRTHS[Y_BIRTH == t][0] * 1e4 / denom
            tfr_cal.append(tfr)
            before = male.sum() + female.sum()
            nm, nf, births = step_population(male, female, tfr, p_m, p_f,
                                             1.11, w)
            after = nm.sum() + nf.sum()
            rows.append(dict(year=t, total=after / 1e4, births=births / 1e4,
                             deaths=(before + births - after) / 1e4,
                             a0_15=(nm[:16].sum() + nf[:16].sum()) / 1e4,
                             a16_59=(nm[16:60].sum() + nf[16:60].sum()) / 1e4,
                             a60=(nm[60:].sum() + nf[60:].sum()) / 1e4,
                             a65=(nm[65:].sum() + nf[65:].sum()) / 1e4))
            male, female = nm, nf
        return tfr_cal, pd.DataFrame(rows), male, female

    # 以 2021—2024 年死亡人口合计为控制数，二次标定死亡水平
    target_deaths = float(np.sum(DEATHS[(Y_BIRTH >= 2021) & (Y_BIRTH <= 2024)]))
    def death_gap(lam):
        _, c, _, _ = run_calibration(lam)
        return float(c.loc[c.year >= 2021, "deaths"].sum()) - target_deaths
    lam = float(brentq(death_gap, 0.70, 1.10, xtol=1e-5))
    tfr_cal, cal, male, female = run_calibration(lam)
    cal["tfr"] = tfr_cal
    male_cal, female_cal = male.copy(), female.copy()

    # 固定 2020 年生育率的外推检验
    male, female = male0.copy(), female0.copy()
    fixed_rows = []
    for t in range(2021, 2025):
        p_m = survival_ratios(PARAMS_M, lam)
        p_f = survival_ratios(PARAMS_F, lam)
        before = male.sum() + female.sum()
        nm, nf, births = step_population(male, female, tfr_cal[0],
                                         p_m, p_f, 1.11, w)
        after = nm.sum() + nf.sum()
        fixed_rows.append(dict(year=t, total=after / 1e4,
                               births=births / 1e4,
                               deaths=(before + births - after) / 1e4))
        male, female = nm, nf
    fixed = pd.DataFrame(fixed_rows)

    # 情景预测 2025—2050
    horizons = np.arange(2025, 2051)
    def tfr_path(kind):
        if kind == "low":
            return np.full_like(horizons, 0.90, dtype=float)
        if kind == "medium":
            return np.minimum(1.10 + 0.008 * (horizons - 2025), 1.30)
        return np.minimum(1.35 + 0.0125 * (horizons - 2025), 1.65)
    mort = lam * np.exp(-0.005 * (horizons - 2020))
    srb = np.maximum(1.06, 1.11 - 0.002 * (horizons - 2020))

    scen = {}
    end_state = {}
    for kind in ["low", "medium", "high"]:
        proj, m_end, f_end = project(male_cal, female_cal,
                                     tfr_path(kind), mort, srb, w,
                                     start_year=2025)
        scen[kind] = proj
        end_state[kind] = (m_end, f_end)

    def group5(m, f):
        rows = []
        for i in range(20):
            rows.append(dict(group=f"{i*5}-{i*5+4}",
                             male=m[i*5:(i+1)*5].sum() / 1e4,
                             female=f[i*5:(i+1)*5].sum() / 1e4))
        rows.append(dict(group="100+", male=m[100] / 1e4,
                         female=f[100] / 1e4))
        return pd.DataFrame(rows)
    group5(male0, female0).to_csv(
        os.path.join(OUT_DIR, "age_structure_2020.csv"),
        index=False, encoding="utf-8-sig")
    group5(*end_state["medium"]).to_csv(
        os.path.join(OUT_DIR, "age_structure_2050.csv"),
        index=False, encoding="utf-8-sig")

    # 灵敏度分析：以中方案 2050 年总人口为基准
    def sens_run(tfr_shift=0.0, mort_mult=1.0, srb_shift=0.0,
                 female_scale=1.0):
        m = male_cal.copy()
        f = female_cal.copy()
        f[20:40] *= female_scale
        p, _, _ = project(m, f, tfr_path("medium") + tfr_shift,
                          mort * mort_mult,
                          np.clip(srb + srb_shift, 1.0, 1.2), w,
                          start_year=2025)
        return float(p.loc[p.year == 2050, "total"].values[0])
    base_2050 = sens_run()
    sens = [
        ("总和生育率 +0.1", sens_run(tfr_shift=0.1)),
        ("总和生育率 -0.1", sens_run(tfr_shift=-0.1)),
        ("死亡水平 +10%", sens_run(mort_mult=1.10)),
        ("死亡水平 -10%", sens_run(mort_mult=0.90)),
        ("出生性别比 +0.02", sens_run(srb_shift=0.02)),
        ("出生性别比 -0.02", sens_run(srb_shift=-0.02)),
        ("20—39岁女性 +5%", sens_run(female_scale=1.05)),
        ("20—39岁女性 -5%", sens_run(female_scale=0.95)),
    ]
    sens_df = pd.DataFrame(sens, columns=["factor", "total_2050"])
    sens_df["delta"] = sens_df.total_2050 - base_2050

    # Logistic / GM
    logi = fit_logistic()
    gm = gm11(TOTAL[(YEARS >= 2010) & (YEARS <= 2019)])
    gm_years = np.arange(2010, 2051)
    gm_x1 = np.array([gm["predict"](k) for k in range(len(gm_years))])
    gm_pred = np.r_[gm_x1[0], np.diff(gm_x1)]

    # 汇总
    result = dict(
        params_m=PARAMS_M, params_f=PARAMS_F,
        scale=scale, tfr_cal=tfr_cal, lam=lam,
        e0_m=implied_e0(PARAMS_M, lam), e0_f=implied_e0(PARAMS_F, lam),
        cal=cal.to_dict("records"),
        fixed=fixed.to_dict("records"),
        logistic=dict(K=logi["K"], r=logi["r"], p0=logi["p0"]),
        gm=dict(a=gm["a"], b=gm["b"]),
    )
    # 精度检验
    val_years = np.arange(2020, 2025)
    actual_val = TOTAL[np.isin(YEARS, val_years)]
    les_val = cal.total.values
    log_val = logi["pred"][np.isin(YEARS, val_years)]
    gm_val = gm_pred[np.isin(gm_years, val_years)]
    m_les = metrics(actual_val, les_val)
    les_fixed_val = np.r_[actual_val[0], fixed.total.values]
    m_les_fixed = metrics(actual_val, les_fixed_val)
    m_log = metrics(actual_val, log_val)
    m_gm = metrics(actual_val, gm_val)
    m_fit_log = metrics(TOTAL[YEARS <= 2019], logi["fit"])
    m_fit_gm = metrics(TOTAL[(YEARS >= 2010) & (YEARS <= 2019)],
                       gm["fitted"])
    age_actual = np.array([23999, 85798, 31031, 22023], dtype=float)
    age_model = np.array([cal.loc[cal.year == 2024, c].values[0]
                          for c in ["a0_15", "a16_59", "a60", "a65"]])
    m_age = metrics(age_actual, age_model)

    # 常用派生指标（2024 年与 2050 年）
    def row_at(df, year):
        return df.loc[df.year == year].iloc[0]
    medium = scen["medium"]
    all_years = np.r_[YEARS[YEARS <= 2024], medium.year.values]
    all_tot = np.r_[TOTAL[YEARS <= 2024], medium.total.values]
    peak_year = int(all_years[np.argmax(all_tot)])

    summary_rows = []
    for y in [2025, 2030, 2035, 2040, 2045, 2050]:
        for kind in ["low", "medium", "high"]:
            r = scen[kind].loc[scen[kind].year == y].iloc[0]
            summary_rows.append(dict(
                scenario=kind, year=y, total=r.total, births=r.births,
                deaths=r.deaths, child_share=r.child_share,
                work_share=r.work_share, old_share=r.old_share,
                dep_old=r.dep_old, dep_total=r.dep_total,
                median_age=r.median_age))
    summary = pd.DataFrame(summary_rows)

    result.update(dict(
        val=dict(years=val_years.tolist(), actual=actual_val.tolist(),
                 leslie=les_val.tolist(), leslie_fixed=les_fixed_val.tolist(),
                 logistic=log_val.tolist(), gm=gm_val.tolist()),
        metrics=dict(leslie=m_les, leslie_fixed=m_les_fixed,
                     logistic=m_log, gm=m_gm,
                     logistic_fit=m_fit_log, gm_fit=m_fit_gm,
                     age2024=m_age),
        age2024=dict(actual=age_actual.tolist(), model=age_model.tolist()),
        peak_year=peak_year,
        medium_2024=row_at(medium, 2025).to_dict(),
        medium_2050=row_at(medium, 2050).to_dict(),
        sensitivity=sens_df.to_dict("records"),
        base_2050=base_2050,
    ))
    with open(os.path.join(OUT_DIR, "results.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=float)

    cal.to_csv(os.path.join(OUT_DIR, "calibration_2020_2024.csv"),
               index=False, encoding="utf-8-sig")
    fixed.to_csv(os.path.join(OUT_DIR, "fixed_tfr_2021_2024.csv"),
                 index=False, encoding="utf-8-sig")
    for k, v in scen.items():
        v.to_csv(os.path.join(OUT_DIR, f"projection_{k}.csv"),
                 index=False, encoding="utf-8-sig")
    summary.to_csv(os.path.join(OUT_DIR, "scenario_summary.csv"),
                   index=False, encoding="utf-8-sig")
    sens_df.to_csv(os.path.join(OUT_DIR, "sensitivity.csv"),
                   index=False, encoding="utf-8-sig")
    pd.DataFrame({"year": YEARS, "total": TOTAL,
                  "logistic": logi["pred"]}).to_csv(
        os.path.join(OUT_DIR, "logistic_fit.csv"), index=False,
        encoding="utf-8-sig")
    pd.DataFrame({"year": gm_years, "gm": gm_pred}).to_csv(
        os.path.join(OUT_DIR, "gm_fit.csv"), index=False,
        encoding="utf-8-sig")

    print("Siler male:", PARAMS_M)
    print("Siler female:", PARAMS_F)
    print("死亡水平调整系数 lam =", round(lam, 4),
          " 隐含e0: 男", round(result["e0_m"], 2),
          " 女", round(result["e0_f"], 2))
    print("TFR 2020-2024:", np.round(tfr_cal, 4))
    print("\nLeslie 标定拟合 2020-2024:\n", cal.round(1).to_string(index=False))
    print("\n固定 TFR 外推:\n", fixed.round(1).to_string(index=False))
    print("\nLogistic:", logi["K"], logi["r"], logi["p0"])
    print("GM a,b:", gm["a"], gm["b"])
    print("\n精度检验:")
    for k, v in result["metrics"].items():
        print(k, {kk: round(vv, 4) for kk, vv in v.items()})
    print("2024 年龄结构 实际/模型:", age_actual, np.round(age_model, 1))
    print("峰值年:", peak_year)
    print("\n灵敏度（2050年中方案总量=%.1f）:" % base_2050)
    print(sens_df.round(1).to_string(index=False))
    for k in scen:
        p = scen[k]
        print(f"\n{k} 2025/2030/2040/2050:")
        print(p[p.year.isin([2025, 2030, 2040, 2050])].round(1).to_string(index=False))
    return result


if __name__ == "__main__":
    main()
