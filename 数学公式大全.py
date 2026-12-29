#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数学公式大全（小学三年级 ～ 高中）—— 交互式查询与计算程序
==========================================================

功能：
  1. 按学段/分类浏览约 170 条常用数学公式（公式原文 + 文字说明）
  2. 标注［可计算］的公式可直接输入数值代算（支持分数、四则、幂、sqrt、pi）
  3. 标注［演示］的公式回车即可看一个数值演示
  4. 主菜单选 4 可按关键字搜索公式

运行方式：
  命令行：python 数学公式大全.py
  或双击同一文件夹里的 数学公式大全.bat

只使用 Python 标准库，无需安装任何第三方包。
"""

import ast
import math
import sys
from collections import Counter
from fractions import Fraction

# 重定向/管道场景下把输入输出统一切到 UTF-8，避免中文乱码
# （直接在 Windows 终端里运行时走控制台接口，本身不会乱码，此段无副作用）
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# ----------------------------------------------------------------------
# 一、基础设施：安全求值器、格式化、常用小工具
# ----------------------------------------------------------------------

def _num(v):
    """把数字统一成 Fraction（float 按字面转，0.1 → 1/10）。"""
    if isinstance(v, int):
        return Fraction(v)
    return Fraction(str(v))


def safe_eval(expr):
    """求值用户输入的算式。只允许：数字、+ - * / % // **、括号、
    sqrt()/abs()、pi、e、逗号分组的一串数。其余语法一律拒绝。"""
    expr = expr.strip()
    if not expr:
        raise ValueError("空输入")
    tree = ast.parse(expr, mode="eval")
    return _eval_node(tree.body)


def _eval_node(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) \
            and not isinstance(n.value, bool):
        return _num(n.value)
    if isinstance(n, (ast.Tuple, ast.List)):
        return tuple(_eval_node(e) for e in n.elts)
    if isinstance(n, ast.BinOp):
        l = _eval_node(n.left)
        r = _eval_node(n.right)
        op = n.op
        if isinstance(op, ast.Add):
            return l + r
        if isinstance(op, ast.Sub):
            return l - r
        if isinstance(op, ast.Mult):
            return l * r
        if isinstance(op, ast.Div):
            return l / r
        if isinstance(op, ast.FloorDiv):
            return l // r
        if isinstance(op, ast.Mod):
            return l % r
        if isinstance(op, ast.Pow):
            if isinstance(l, (int, Fraction)) and isinstance(r, (int, Fraction)) \
                    and float(l) < 0 and float(r) != int(float(r)):
                raise ValueError("负数不能开非整数次方")
            return l ** r
        raise ValueError("不支持的运算符")
    if isinstance(n, ast.UnaryOp):
        v = _eval_node(n.operand)
        if isinstance(n.op, ast.USub):
            return -v
        if isinstance(n.op, ast.UAdd):
            return +v
        raise ValueError("不支持的一元运算")
    if isinstance(n, ast.Name):
        if n.id == "pi":
            return math.pi
        if n.id == "e":
            return math.e
        raise ValueError("未知符号 " + n.id)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and len(n.args) == 1:
        if n.func.id == "sqrt":
            v = float(_eval_node(n.args[0]))
            if v < 0:
                raise ValueError("sqrt 的参数不能为负数")
            return math.sqrt(v)
        if n.func.id == "abs":
            return abs(_eval_node(n.args[0]))
    raise ValueError("表达式包含不允许的内容")


def fmt(x):
    """把计算结果转成好看的字符串：分数显示 a/b 并附小数，float 去尾零。"""
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return str(x.numerator)
        return f"{x} ≈ {float(x):.6g}"
    if isinstance(x, float):
        r = round(x, 9)
        if abs(r) < 1e15 and abs(r - round(r)) < 1e-9:
            return str(int(round(r)))
        return f"{x:.6g}"
    return str(x)


def rad(x):
    """角度（度）转弧度。"""
    return math.radians(float(x))


def C(n, k):
    """组合数 C(n, k)。"""
    n, k = int(n), int(k)
    if k < 0 or k > n:
        return Fraction(0)
    return math.factorial(n) // (math.factorial(k) * math.factorial(n - k))


def Perm(n, m):
    """排列数 A(n, m)。"""
    n, m = int(n), int(m)
    if m < 0 or m > n:
        return Fraction(0)
    return math.factorial(n) // math.factorial(n - m)


def mean(xs):
    return sum(xs) / len(xs)


def variance(xs):
    m = mean(xs)
    return sum((x - m) ** 2 for x in xs) / len(xs)


def median(xs):
    s = sorted(float(x) for x in xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def mode(xs):
    c = Counter(xs)
    best = max(c.values())
    return [x for x, cnt in c.items() if cnt == best]


def logb(a, x):
    return math.log(float(x), float(a))


def quadratic(a, b, c):
    """一元二次方程 ax²+bx+c=0 的求根情况。"""
    if a == 0:
        return "a 不能为 0，否则不是一元二次方程"
    d = b * b - 4 * a * c
    dd = float(d)
    if dd < 0:
        return f"Δ = {fmt(d)} < 0，方程无实数根（有两个共轭虚根）"
    if dd == 0:
        return f"Δ = 0，方程有两个相等的实数根：x = {fmt(-b / (2 * a))}"
    r = math.sqrt(dd)
    fa, fb = float(a), float(b)
    return (f"Δ = {fmt(d)} > 0，两个实数根："
            f"x1 = {fmt((-fb + r) / (2 * fa))}，x2 = {fmt((-fb - r) / (2 * fa))}")


def _exp_var(xs, ps):
    E = sum(x * p for x, p in zip(xs, ps))
    D = sum((x - E) ** 2 * p for x, p in zip(xs, ps))
    return f"E(X) = {fmt(E)}，D(X) = {fmt(D)}"


def _corr(x, y):
    mx, my = mean(x), mean(y)
    sxy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    sxx = sum((xi - mx) ** 2 for xi in x)
    syy = sum((yi - my) ** 2 for yi in y)
    r = float(sxy) / math.sqrt(float(sxx) * float(syy))
    return f"相关系数 r = {r:.4f}"


def _regress(x, y):
    mx, my = mean(x), mean(y)
    b = float(sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
              / sum((xi - mx) ** 2 for xi in x))
    a = float(my) - b * float(mx)
    return f"回归直线：y = {b:.6g} x + {a:.6g}（斜率 = Σ(x-x̄)(y-ȳ)/Σ(x-x̄)²）"


# ----------------------------------------------------------------------
# 二、公式库
#     F(学段, 分类, 名称, 公式原文, 说明, 参数表, 计算函数)
#     params 为空且 calc=None → 纯性质/法则；有 calc 无 params → 数值演示
# ----------------------------------------------------------------------

def F(stage, cat, name, expr, note, params=None, calc=None):
    return {"stage": stage, "cat": cat, "name": name, "expr": expr,
            "note": note, "params": params or {}, "calc": calc}


PRIMARY = [
    # ------------------------ 四则运算与运算律 ------------------------
    F("小学", "四则运算与运算律", "加法交换律", "a + b = b + a",
      "交换两个加数的位置，和不变。常用于加法验算。",
      {"a": "第一个加数", "b": "第二个加数"},
      lambda a, b: f"a+b = {fmt(a + b)}，b+a = {fmt(b + a)}，两式相等"),

    F("小学", "四则运算与运算律", "加法结合律", "(a + b) + c = a + (b + c)",
      "三个数相加，先把前两个数相加，或者先把后两个数相加，和不变。",
      {"a": "第一个数", "b": "第二个数", "c": "第三个数"},
      lambda a, b, c: f"(a+b)+c = {fmt(a + b + c)}，a+(b+c) = {fmt(a + b + c)}，两式相等"),

    F("小学", "四则运算与运算律", "乘法交换律", "a × b = b × a",
      "交换两个因数的位置，积不变。",
      {"a": "第一个因数", "b": "第二个因数"},
      lambda a, b: f"a×b = {fmt(a * b)}，b×a = {fmt(b * a)}，两式相等"),

    F("小学", "四则运算与运算律", "乘法结合律", "(a × b) × c = a × (b × c)",
      "三个数相乘，先乘前两个或先乘后两个，积不变。如 25×4×7 先算 25×4=100 更简便。",
      {"a": "第一个数", "b": "第二个数", "c": "第三个数"},
      lambda a, b, c: f"(a×b)×c = {fmt(a * b * c)}，a×(b×c) = {fmt(a * (b * c))}，两式相等"),

    F("小学", "四则运算与运算律", "乘法分配律", "(a + b) × c = a × c + b × c",
      "两个数的和乘一个数，等于把它们分别乘这个数再相加。简便运算核心公式。",
      {"a": "第一个数", "b": "第二个数", "c": "共同的乘数"},
      lambda a, b, c: f"(a+b)×c = {fmt((a + b) * c)}，a×c + b×c = {fmt(a * c + b * c)}，两式相等"),

    F("小学", "四则运算与运算律", "减法的性质", "a − b − c = a − (b + c)",
      "一个数连续减去两个数，等于减去这两个数的和。如 100−28−72 = 100−(28+72) = 0。",
      {"a": "被减数", "b": "第一个减数", "c": "第二个减数"},
      lambda a, b, c: f"a−b−c = {fmt(a - b - c)}，a−(b+c) = {fmt(a - (b + c))}，两式相等"),

    F("小学", "四则运算与运算律", "除法的性质", "a ÷ b ÷ c = a ÷ (b × c)",
      "一个数连续除以两个数，等于除以这两个数的积（b、c 不为 0）。如 1000÷25÷4 = 1000÷100 = 10。",
      {"a": "被除数", "b": "第一个除数", "c": "第二个除数"},
      lambda a, b, c: f"a÷b÷c = {fmt(a / b / c)}，a÷(b×c) = {fmt(a / (b * c))}，两式相等"),

    F("小学", "四则运算与运算律", "商不变的性质", "a ÷ b = (a × k) ÷ (b × k)",
      "被除数和除数同时乘（或除以）相同的数（0 除外），商不变。分数的基本性质与此同理。",
      {"a": "被除数", "b": "除数", "k": "同乘的数（不为 0）"},
      lambda a, b, k: f"(a×k)÷(b×k) = {fmt(a * k / (b * k))}，a÷b = {fmt(a / b)}，两式相等"),

    F("小学", "四则运算与运算律", "带余除法（有余数的除法）",
      "被除数 = 除数 × 商 + 余数（0 ≤ 余数 < 除数）",
      "a ÷ b = q …… r。验算有余数的除法时用：除数×商+余数 应等于被除数。",
      {"a": "被除数", "b": "除数"},
      lambda a, b: f"商 = {fmt(a // b)}，余数 = {fmt(a % b)}；"
                   f"验证：{fmt(b)}×{fmt(a // b)}+{fmt(a % b)} = {fmt(b * (a // b) + a % b)}"),

    # ------------------------ 应用题与百分数 ------------------------
    F("小学", "应用题与百分数", "和差问题", "大数 = (和 + 差) ÷ 2，小数 = (和 − 差) ÷ 2",
      "已知两数的和与差，求这两个数。如和是 20、差是 4，则大数 12、小数 8。",
      {"s": "两数之和", "d": "两数之差"},
      lambda s, d: f"大数 = {fmt((s + d) / 2)}，小数 = {fmt((s - d) / 2)}"),

    F("小学", "应用题与百分数", "平均数", "平均数 = 总数量 ÷ 总份数",
      "求几个数的平均数：把所有数加起来除以个数。输入一组数（逗号分隔）即可。",
      {"data": "一组数，用逗号分隔，如 3,5,8"},
      lambda data: f"平均数 = {fmt(mean(data))}（共 {len(data)} 个数）"),

    F("小学", "应用题与百分数", "相遇问题", "相遇路程 = 速度和 × 相遇时间",
      "两人相向而行：相遇时间 = 总路程 ÷ 速度和。",
      {"v1": "甲的速度", "v2": "乙的速度", "t": "相遇时间"},
      lambda v1, v2, t: f"相遇路程 = ({fmt(v1)}+{fmt(v2)})×{fmt(t)} = {fmt((v1 + v2) * t)}"),

    F("小学", "应用题与百分数", "追及问题", "追及时间 = 路程差 ÷ 速度差",
      "快者追慢者（同向而行）：追上所需时间 = 初始距离 ÷ 速度差。",
      {"s": "路程差（初始距离）", "dv": "速度差（快 − 慢）"},
      lambda s, dv: f"追及时间 = {fmt(s)} ÷ {fmt(dv)} = {fmt(s / dv)}"),

    F("小学", "应用题与百分数", "工程问题", "合作时间 = 1 ÷ (1/a + 1/b)",
      "把工作总量看作 1：a 天完成的工作效率是 1/a，b 天完成的是 1/b，合作时间为 1÷(1/a+1/b)。",
      {"a": "甲单独完成的天数", "b": "乙单独完成的天数"},
      lambda a, b: f"合作时间 = 1 ÷ ({fmt(1 / a)} + {fmt(1 / b)}) = {fmt(1 / (1 / a + 1 / b))} 天"),

    F("小学", "应用题与百分数", "鸡兔同笼（假设法）",
      "兔数 = (总脚数 − 2 × 总头数) ÷ 2，鸡数 = 总头数 − 兔数",
      "假设全是鸡则脚少一半，多出的脚数 ÷ 每只兔多出的 2 只脚 = 兔的只数。",
      {"h": "总头数", "f": "总脚数"},
      lambda h, f: f"兔 = ({fmt(f)} − 2×{fmt(h)}) ÷ 2 = {fmt((f - 2 * h) / 2)} 只，"
                   f"鸡 = {fmt(h - (f - 2 * h) / 2)} 只（结果应为非负整数，否则数据有误）"),

    F("小学", "应用题与百分数", "植树问题① 两端都栽",
      "棵数 = 总长 ÷ 间距 + 1（间隔数 = 总长 ÷ 间距）",
      "在一条线段两端都植树：棵数比间隔数多 1。",
      {"L": "路长", "d": "间距"},
      lambda L, d: f"间隔数 = {fmt(L / d)}，棵数 = {fmt(L / d + 1)}"),

    F("小学", "应用题与百分数", "植树问题② 一端栽或环形",
      "棵数 = 总长 ÷ 间距",
      "一端栽一端不栽（或围成圆圈植树）：棵数等于间隔数。",
      {"L": "路长（周长）", "d": "间距"},
      lambda L, d: f"棵数 = 间隔数 = {fmt(L / d)}"),

    F("小学", "应用题与百分数", "植树问题③ 两端都不栽",
      "棵数 = 总长 ÷ 间距 − 1",
      "两端都不栽：棵数比间隔数少 1。",
      {"L": "路长", "d": "间距"},
      lambda L, d: f"间隔数 = {fmt(L / d)}，棵数 = {fmt(L / d - 1)}"),

    F("小学", "应用题与百分数", "方阵问题", "最外层人数 = 每边人数 × 4 − 4",
      "实心方阵总人数 = 每边人数²；每向里一层，每边人数少 2、层人数少 8。",
      {"n": "最外层每边人数"},
      lambda n: f"最外层人数 = {fmt(4 * n - 4)}，实心方阵总人数 = {fmt(n * n)}"),

    F("小学", "应用题与百分数", "利息公式", "利息 = 本金 × 利率 × 存期",
      "利率按年写小数：年利率 2.25% 就输入 0.0225。到期本息合计 = 本金 + 利息。",
      {"p": "本金（元）", "r": "利率（小数）", "t": "存期（年）"},
      lambda p, r, t: f"利息 = {fmt(p * r * t)} 元，到期本息合计 = {fmt(p * (1 + r * t))} 元"),

    F("小学", "应用题与百分数", "折扣问题", "现价 = 原价 × 折扣数 ÷ 10",
      "八折就是原价的 8/10：折扣数输入 8。几几折（如八五折）输入 8.5。",
      {"orig": "原价（元）", "d": "折扣数（8 表示八折）"},
      lambda orig, d: f"现价 = {fmt(orig)}×{fmt(d)}÷10 = {fmt(orig * d / 10)} 元"),

    F("小学", "应用题与百分数", "百分率（出勤率、合格率等）",
      "百分率 = 部分量 ÷ 总量 × 100%",
      "求一个数是另一个数的百分之几。如 48 ÷ 50 × 100% = 96%。",
      {"part": "部分量", "total": "总量"},
      lambda part, total: f"百分率 = {fmt(part / total * 100)}%"),

    F("小学", "应用题与百分数", "正比例关系", "y ÷ x = k（一定）",
      "两种量比值一定 → 成正比例（如速度一定，路程与时间）。输入一对 y、x 算比值 k。",
      {"y": "y 的值", "x": "x 的值（不为 0）"},
      lambda y, x: f"k = y÷x = {fmt(y / x)}（k 一定时 y 与 x 成正比例）"),

    F("小学", "应用题与百分数", "反比例关系", "x × y = k（一定）",
      "两种量乘积一定 → 成反比例（如路程一定，速度与时间）。输入一对 x、y 算乘积 k。",
      {"x": "x 的值", "y": "y 的值"},
      lambda x, y: f"k = x×y = {fmt(x * y)}（k 一定时 x 与 y 成反比例）"),

    F("小学", "应用题与百分数", "解比例（比例的基本性质）",
      "a : b = c : x → a × x = b × c → x = b × c ÷ a",
      "在比例里，两个内项的积等于两个外项的积，据此解出未知项。",
      {"a": "比例第一项", "b": "比例第二项", "c": "比例第三项"},
      lambda a, b, c: f"x = {fmt(b)}×{fmt(c)}÷{fmt(a)} = {fmt(b * c / a)}"),

    # ------------------------ 平面图形 ------------------------
    F("小学", "平面图形", "长方形周长", "C = (a + b) × 2",
      "a、b 分别为长和宽。",
      {"a": "长", "b": "宽"},
      lambda a, b: f"周长 C = ({fmt(a)}+{fmt(b)})×2 = {fmt((a + b) * 2)}"),

    F("小学", "平面图形", "长方形面积", "S = a × b",
      "长 × 宽。",
      {"a": "长", "b": "宽"},
      lambda a, b: f"面积 S = {fmt(a * b)}"),

    F("小学", "平面图形", "正方形周长", "C = 4a",
      "边长 × 4。",
      {"a": "边长"},
      lambda a: f"周长 C = {fmt(4 * a)}"),

    F("小学", "平面图形", "正方形面积", "S = a²",
      "边长 × 边长。",
      {"a": "边长"},
      lambda a: f"面积 S = {fmt(a * a)}"),

    F("小学", "平面图形", "平行四边形面积", "S = a × h",
      "底 × 高（高是底边上的高）。",
      {"a": "底", "h": "高"},
      lambda a, h: f"面积 S = {fmt(a * h)}"),

    F("小学", "平面图形", "三角形面积", "S = a × h ÷ 2",
      "底 × 高 ÷ 2（与它等底等高的平行四边形面积的一半）。",
      {"a": "底", "h": "高"},
      lambda a, h: f"面积 S = {fmt(a * h / 2)}"),

    F("小学", "平面图形", "梯形面积", "S = (a + b) × h ÷ 2",
      "(上底 + 下底) × 高 ÷ 2。",
      {"a": "上底", "b": "下底", "h": "高"},
      lambda a, b, h: f"面积 S = ({fmt(a)}+{fmt(b)})×{fmt(h)}÷2 = {fmt((a + b) * h / 2)}"),

    F("小学", "平面图形", "圆的周长", "C = 2πr = πd",
      "π 取 3.14159…。直径 d = 2r。",
      {"r": "半径"},
      lambda r: f"周长 C = 2π×{fmt(r)} = {fmt(2 * math.pi * float(r))}"),

    F("小学", "平面图形", "圆的面积", "S = πr²",
      "圆周率 × 半径的平方。",
      {"r": "半径"},
      lambda r: f"面积 S = π×{fmt(r)}² = {fmt(math.pi * float(r) ** 2)}"),

    F("小学", "平面图形", "圆环面积", "S = π(R² − r²)",
      "大圆面积减去小圆面积。R 为外圆半径，r 为内圆半径。",
      {"R": "外圆半径", "r": "内圆半径"},
      lambda R, r: f"圆环面积 = π×({fmt(R)}²−{fmt(r)}²) = {fmt(math.pi * float(R ** 2 - r ** 2))}"),

    F("小学", "平面图形", "扇形面积", "S = πr² × n / 360",
      "n 为圆心角度数：扇形面积占整个圆的比例就是 n/360。",
      {"n": "圆心角度数", "r": "半径"},
      lambda n, r: f"扇形面积 = {fmt(math.pi * float(r) ** 2 * float(n) / 360)}"),

    # ------------------------ 立体图形 ------------------------
    F("小学", "立体图形", "长方体棱长总和", "L = (a + b + h) × 4",
      "长、宽、高各 4 条。",
      {"a": "长", "b": "宽", "h": "高"},
      lambda a, b, h: f"棱长总和 = ({fmt(a)}+{fmt(b)}+{fmt(h)})×4 = {fmt((a + b + h) * 4)}"),

    F("小学", "立体图形", "长方体表面积", "S = (ab + bc + ac) × 2",
      "六个面两两相对，各算一遍乘 2。",
      {"a": "长", "b": "宽", "c": "高"},
      lambda a, b, c: f"表面积 = ({fmt(a * b)}+{fmt(b * c)}+{fmt(a * c)})×2 = {fmt((a * b + b * c + a * c) * 2)}"),

    F("小学", "立体图形", "长方体体积", "V = a × b × c（= 底面积 × 高）",
      "长 × 宽 × 高。",
      {"a": "长", "b": "宽", "c": "高"},
      lambda a, b, c: f"体积 V = {fmt(a * b * c)}"),

    F("小学", "立体图形", "正方体棱长总和", "L = 12a",
      "12 条棱都相等。",
      {"a": "棱长"},
      lambda a: f"棱长总和 = {fmt(12 * a)}"),

    F("小学", "立体图形", "正方体表面积", "S = 6a²",
      "6 个面都是相同的正方形。",
      {"a": "棱长"},
      lambda a: f"表面积 = 6×{fmt(a * a)} = {fmt(6 * a * a)}"),

    F("小学", "立体图形", "正方体体积", "V = a³",
      "棱长 × 棱长 × 棱长。",
      {"a": "棱长"},
      lambda a: f"体积 V = {fmt(a * a * a)}"),

    F("小学", "立体图形", "圆柱侧面积", "S侧 = 2πrh（= 底面周长 × 高）",
      "侧面展开是长方形：长为底面周长 2πr，宽为高 h。",
      {"r": "底面半径", "h": "高"},
      lambda r, h: f"侧面积 = 2π×{fmt(r)}×{fmt(h)} = {fmt(2 * math.pi * float(r) * float(h))}"),

    F("小学", "立体图形", "圆柱表面积", "S表 = 2πrh + 2πr²",
      "侧面积加上下两个底面（2 个圆）。",
      {"r": "底面半径", "h": "高"},
      lambda r, h: f"表面积 = {fmt(2 * math.pi * float(r) * float(h) + 2 * math.pi * float(r) ** 2)}"),

    F("小学", "立体图形", "圆柱体积", "V = πr²h（= 底面积 × 高）",
      "底面积 S = πr²，再乘高。",
      {"r": "底面半径", "h": "高"},
      lambda r, h: f"体积 V = π×{fmt(r)}²×{fmt(h)} = {fmt(math.pi * float(r) ** 2 * float(h))}"),

    F("小学", "立体图形", "圆锥体积", "V = (1/3) πr²h",
      "圆锥体积 = 等底等高圆柱体积的 1/3。",
      {"r": "底面半径", "h": "高"},
      lambda r, h: f"体积 V = (1/3)π×{fmt(r)}²×{fmt(h)} = {fmt(math.pi * float(r) ** 2 * float(h) / 3)}"),
]

def _heron_area(a, b, c):
    """海伦公式求三角形面积；三边构不成三角形时返回 None。"""
    p = (a + b + c) / 2
    if float(p) <= float(a) or float(p) <= float(b) or float(p) <= float(c):
        return None
    return math.sqrt(float(p * (p - a) * (p - b) * (p - c)))


def _inradius(a, b, c):
    s = _heron_area(a, b, c)
    if s is None:
        return "这三条边构不成三角形（任意两边之和必须大于第三边）"
    return f"面积 S = {fmt(s)}，内切圆半径 r = 2S/周长 = {fmt(2 * s / (a + b + c))}"


def _heron_str(a, b, c):
    s = _heron_area(a, b, c)
    if s is None:
        return "这三条边构不成三角形（任意两边之和必须大于第三边）"
    return f"半周长 p = {fmt((a + b + c) / 2)}，面积 S = {fmt(s)}"


JUNIOR = [
    # ------------------------ 数与式 ------------------------
    F("初中", "数与式", "同底数幂相乘", "a^m · a^n = a^(m+n)",
      "底数不变，指数相加。如 2³×2⁴ = 2⁷。",
      {"a": "底数", "m": "第一个指数", "n": "第二个指数"},
      lambda a, m, n: f"a^m·a^n = {fmt(a)}^({fmt(m)}+{fmt(n)}) = {fmt(a ** (m + n))}"),

    F("初中", "数与式", "幂的乘方", "(a^m)^n = a^(m·n)",
      "底数不变，指数相乘。",
      {"a": "底数", "m": "内层指数", "n": "外层指数"},
      lambda a, m, n: f"(a^m)^n = {fmt((a ** m) ** n)}，a^(m·n) = {fmt(a ** (m * n))}，两式相等"),

    F("初中", "数与式", "积的乘方", "(a·b)^n = a^n · b^n",
      "积的乘方等于乘方的积。",
      {"a": "第一个因数", "b": "第二个因数", "n": "指数"},
      lambda a, b, n: f"(ab)^n = {fmt((a * b) ** n)}，a^n·b^n = {fmt(a ** n * b ** n)}，两式相等"),

    F("初中", "数与式", "同底数幂相除", "a^m ÷ a^n = a^(m−n)",
      "底数不变，指数相减（a ≠ 0）。",
      {"a": "底数（不为 0）", "m": "被除数的指数", "n": "除数的指数"},
      lambda a, m, n: f"a^m÷a^n = {fmt(a ** (m - n))}"),

    F("初中", "数与式", "零指数与负整数指数幂", "a⁰ = 1（a≠0）；a^(−p) = 1 / a^p",
      "任何非零数的 0 次幂等于 1；负指数幂等于正指数幂的倒数。",
      {"a": "底数（不为 0）", "p": "正整数指数"},
      lambda a, p: f"a⁰ = 1；a^(−{fmt(p)}) = 1/{fmt(a)}^{fmt(p)} = {fmt(a ** (-p))}"),

    F("初中", "数与式", "平方差公式", "(a + b)(a − b) = a² − b²",
      "两个数的和与这两个数的差的积等于平方差。乘法公式中最常用的一条。",
      {"a": "第一个数", "b": "第二个数"},
      lambda a, b: f"(a+b)(a−b) = {fmt((a + b) * (a - b))}，a²−b² = {fmt(a * a - b * b)}，两式相等"),

    F("初中", "数与式", "完全平方公式", "(a ± b)² = a² ± 2ab + b²",
      "两数和（差）的平方等于平方和加（减）积的 2 倍。常与因式分解反向使用。",
      {"a": "第一个数", "b": "第二个数"},
      lambda a, b: f"(a+b)² = {fmt((a + b) ** 2)} = a²+2ab+b² = {fmt(a * a + 2 * a * b + b * b)}；"
                   f"(a−b)² = {fmt((a - b) ** 2)}"),

    F("初中", "数与式", "完全立方公式（拓展）",
      "(a + b)³ = a³ + 3a²b + 3ab² + b³",
      "对应因式分解：a³+b³+3ab(a+b) = (a+b)³。选学拓展，高中数列因式分解会用到。",
      {"a": "第一个数", "b": "第二个数"},
      lambda a, b: f"(a+b)³ = {fmt((a + b) ** 3)}，"
                   f"a³+3a²b+3ab²+b³ = {fmt(a ** 3 + 3 * a * a * b + 3 * a * b * b + b ** 3)}，两式相等"),

    F("初中", "数与式", "立方和与立方差公式（拓展）",
      "a³ + b³ = (a + b)(a² − ab + b²)；a³ − b³ = (a − b)(a² + ab + b²)",
      "因式分解的高频工具：立方和（差）可拆成一次因式乘二次因式。",
      {"a": "第一个数", "b": "第二个数"},
      lambda a, b: f"a³+b³ = {fmt(a ** 3 + b ** 3)}，(a+b)(a²−ab+b²) = {fmt((a + b) * (a * a - a * b + b * b))}，两式相等"),

    F("初中", "数与式", "二次根式乘法", "√a · √b = √(ab)（a ≥ 0，b ≥ 0）",
      "积的算术平方根等于算术平方根的积。",
      {"a": "第一个被开方数", "b": "第二个被开方数"},
      lambda a, b: f"√{fmt(a)}·√{fmt(b)} = {fmt(math.sqrt(float(a) * float(b)))}，"
                   f"√(ab) = {fmt(math.sqrt(float(a * b)))}，两式相等"),

    F("初中", "数与式", "二次根式除法", "√a ÷ √b = √(a/b)（a ≥ 0，b > 0）",
      "商的算术平方根等于算术平方根的商。",
      {"a": "被开方数（分子）", "b": "被开方数（分母）"},
      lambda a, b: f"√{fmt(a)}÷√{fmt(b)} = {fmt(math.sqrt(float(a) / float(b)))}，"
                   f"√(a/b) = {fmt(math.sqrt(float(a) / float(b)))}，两式相等"),

    F("初中", "数与式", "分母有理化", "1 / (√a + √b) = (√a − √b) / (a − b)",
      "分子分母同乘 (√a−√b)，利用平方差去掉分母中的根号（a ≠ b）。",
      {"a": "第一个被开方数", "b": "第二个被开方数"},
      lambda a, b: ("a 与 b 相等时分母 a−b = 0，没有有理化意义"
                    if float(a) == float(b) else
                    f"1/(√{fmt(a)}+√{fmt(b)}) = {fmt(1 / (math.sqrt(float(a)) + math.sqrt(float(b))))}，"
                    f"有理化后 = {fmt((math.sqrt(float(a)) - math.sqrt(float(b))) / (float(a) - float(b)))}")),

    # ------------------------ 方程与函数 ------------------------
    F("初中", "方程与函数", "一元二次方程求根公式",
      "x = (−b ± √(b² − 4ac)) / 2a",
      "ax²+bx+c=0（a≠0）的求根公式。先把方程化成一般式再代入。",
      {"a": "二次项系数", "b": "一次项系数", "c": "常数项"},
      quadratic),

    F("初中", "方程与函数", "根的判别式", "Δ = b² − 4ac",
      "Δ>0 有两个不相等的实数根；Δ=0 有两个相等的实数根；Δ<0 无实数根。",
      {"a": "二次项系数", "b": "一次项系数", "c": "常数项"},
      lambda a, b, c: (lambda d: f"Δ = {fmt(d)}"
                      + ("，有两个不相等的实数根" if float(d) > 0
                         else "，有两个相等的实数根" if float(d) == 0
                         else "，无实数根"))(b * b - 4 * a * c)),

    F("初中", "方程与函数", "韦达定理（根与系数的关系）",
      "x1 + x2 = −b/a，x1 · x2 = c/a",
      "不解方程就能求两根之和与两根之积（Δ ≥ 0 时）。也用于构造方程。",
      {"a": "二次项系数", "b": "一次项系数", "c": "常数项"},
      lambda a, b, c: f"x1+x2 = {fmt(-b / a)}，x1·x2 = {fmt(c / a)}"),

    F("初中", "方程与函数", "一次函数", "y = kx + b（k ≠ 0）",
      "k 是斜率（变化率），b 是与 y 轴交点。k>0 上升，k<0 下降。b=0 时为正比例函数。",
      {"k": "斜率 k", "b": "截距 b", "x": "自变量 x"},
      lambda k, b, x: f"y = {fmt(k)}×{fmt(x)} + {fmt(b)} = {fmt(k * x + b)}"),

    F("初中", "方程与函数", "反比例函数", "y = k / x（k ≠ 0）",
      "图象是双曲线。k>0 在一、三象限，k<0 在二、四象限。",
      {"k": "系数 k", "x": "自变量 x（不为 0）"},
      lambda k, x: f"y = {fmt(k)} ÷ {fmt(x)} = {fmt(k / x)}"),

    F("初中", "方程与函数", "二次函数顶点坐标", "顶点 ( −b/2a，(4ac − b²)/4a )",
      "对称轴 x = −b/2a。a>0 开口向上，顶点处取最小值；a<0 开口向下，取最大值。",
      {"a": "二次项系数", "b": "一次项系数", "c": "常数项"},
      lambda a, b, c: f"对称轴 x = {fmt(-b / (2 * a))}，顶点 = "
                      f"({fmt(-b / (2 * a))}, {fmt((4 * a * c - b * b) / (4 * a))})，"
                      f"{'最小' if float(a) > 0 else '最大'}值 = {fmt((4 * a * c - b * b) / (4 * a))}"),

    F("初中", "方程与函数", "二次函数的三种形式",
      "一般式 y = ax² + bx + c；顶点式 y = a(x − h)² + k；交点式 y = a(x − x1)(x − x2)",
      "已知顶点设顶点式，已知与 x 轴交点设交点式；三者可互相转化。顶点 (h, k)，交点式要求 Δ>0。",
      None, None),

    F("初中", "方程与函数", "基本不等式（均值不等式）",
      "a + b ≥ 2√(ab)（a > 0，b > 0）",
      "和一定时积有最大值，积一定时和有最小值；取等号的条件是 a = b。",
      {"a": "第一个正数", "b": "第二个正数"},
      lambda a, b: (f"算术平均 (a+b)/2 = {fmt((a + b) / 2)}，几何平均 √(ab) = {fmt(math.sqrt(float(a * b)))}"
                    if float(a) > 0 and float(b) > 0 else "要求 a、b 都是正数")),

    # ------------------------ 三角形与四边形 ------------------------
    F("初中", "三角形与四边形", "三角形内角和定理", "∠A + ∠B + ∠C = 180°",
      "任意三角形三个内角和都是 180°。多边形内角和见后面公式。",
      None, None),

    F("初中", "三角形与四边形", "三角形外角定理",
      "外角 = 与它不相邻的两个内角之和",
      "三角形每个顶点处的外角等于另外两个内角的和。",
      None, None),

    F("初中", "三角形与四边形", "三角形三边关系",
      "两边之和 > 第三边（即 |a − b| < c < a + b）",
      "判断三条线段能否围成三角形，只需检查较短两边之和是否大于最长边。",
      {"a": "第一边", "b": "第二边", "c": "第三边"},
      lambda a, b, c: (f"可以构成三角形"
                       if float(a) + float(b) > float(c) and float(a) + float(c) > float(b)
                       and float(b) + float(c) > float(a) else "不能构成三角形")),

    F("初中", "三角形与四边形", "勾股定理", "a² + b² = c²（c 为斜边）",
      "直角三角形两直角边的平方和等于斜边的平方。已知两直角边求斜边。",
      {"a": "直角边 1", "b": "直角边 2"},
      lambda a, b: f"斜边 c = √({fmt(a * a)}+{fmt(b * b)}) = {fmt(math.sqrt(float(a * a + b * b)))}"),

    F("初中", "三角形与四边形", "勾股定理逆定理",
      "若 a² + b² = c²，则 ∠C = 90°",
      "反过来用：最长边的平方等于另两边平方和 → 直角三角形。用于判定。",
      {"a": "第一边", "b": "第二边", "c": "最长边"},
      lambda a, b, c: (f"a²+b² = {fmt(a * a + b * b)}，c² = {fmt(c * c)} → "
                       + ("是直角三角形（c 所对角为 90°）" if float(a * a + b * b) == float(c * c)
                          else "不是直角三角形"))),

    F("初中", "三角形与四边形", "直角三角形斜边中线定理",
      "斜边上的中线 = 斜边的一半",
      "直角三角形斜边上的中线等于斜边的一半。反过来也可用于找直角。",
      None, None),

    F("初中", "三角形与四边形", "特殊直角三角形的边比",
      "含 45° 角：三边之比 1 : 1 : √2；含 30° 角：三边之比 1 : √3 : 2",
      "30° 所对的直角边是斜边的一半；45° 等腰直角三角形两直角边相等。",
      None, None),

    F("初中", "三角形与四边形", "等边三角形", "高 h = (√3/2)a，面积 S = (√3/4)a²",
      "三边相等的三角形，边长为 a。",
      {"a": "边长"},
      lambda a: f"高 = {fmt(math.sqrt(3) / 2 * float(a))}，面积 = {fmt(math.sqrt(3) / 4 * float(a) ** 2)}"),

    F("初中", "三角形与四边形", "三角形中位线定理",
      "中位线 ∥ 第三边，且等于第三边的一半",
      "连接三角形两边中点的线段叫中位线。与梯形中位线定理配套记忆。",
      None, None),

    F("初中", "三角形与四边形", "相似三角形性质",
      "面积比 = 相似比的平方；周长比 = 相似比",
      "对应边之比为 k 时，周长比为 k，面积比为 k²。高、中线、角平分线之比也为 k。",
      {"k": "相似比 k"},
      lambda k: f"周长比 = {fmt(k)}，面积比 = {fmt(k * k)}"),

    F("初中", "三角形与四边形", "多边形内角和", "内角和 = (n − 2) × 180°",
      "n 边形从任一顶点引 (n−3) 条对角线，把多边形分成 (n−2) 个三角形。",
      {"n": "边数 n"},
      lambda n: f"内角和 = ({fmt(n)}−2)×180° = {fmt((n - 2) * 180)}°"),

    F("初中", "三角形与四边形", "多边形外角和",
      "任意多边形的外角和 = 360°",
      "与边数无关！每个顶点取一个外角。正多边形每个外角 = 360°/n。",
      None, None),

    F("初中", "三角形与四边形", "菱形面积", "S = (对角线 d1 × d2) ÷ 2",
      "菱形（以及两条对角线互相垂直的任意四边形）面积都等于对角线乘积的一半。",
      {"d1": "对角线 1", "d2": "对角线 2"},
      lambda d1, d2: f"面积 S = {fmt(d1 * d2 / 2)}"),

    # ------------------------ 圆 ------------------------
    F("初中", "圆", "垂径定理（计算式）",
      "r² = d² + (弦长/2)²",
      "垂直于弦的直径平分弦。已知半径 r、弦心距 d 求弦长：弦长 = 2√(r²−d²)。",
      {"r": "半径 r", "d": "弦心距 d（圆心到弦的距离）"},
      lambda r, d: ("弦心距 d 不能大于半径 r（此时不存在这条弦）"
                    if float(d) > float(r) else
                    f"半弦 = √({fmt(r * r)}−{fmt(d * d)}) = {fmt(math.sqrt(float(r * r - d * d)))}，"
                    f"弦长 = 2 × 半弦 = {fmt(2 * math.sqrt(float(r * r - d * d)))}")),

    F("初中", "圆", "圆周角定理",
      "同弧所对的圆周角 = 圆心角的一半",
      "同弧或等弧所对圆周角相等；直径所对圆周角是直角。用于圆中角度计算。",
      None, None),

    F("初中", "圆", "弧长公式", "l = nπr / 180",
      "n 为圆心角度数。整圆周长是 2πr，n 度占 n/360。",
      {"n": "圆心角度数", "r": "半径"},
      lambda n, r: f"弧长 l = {fmt(math.pi * float(r) * float(n) / 180)}"),

    F("初中", "圆", "扇形面积", "S = (n/360)πr² = 弧长 l × r ÷ 2",
      "扇形可看作『曲边三角形』：两条公式等价（把弧长当底、半径当高）。",
      {"n": "圆心角度数", "r": "半径"},
      lambda n, r: f"扇形面积 = {fmt(math.pi * float(r) ** 2 * float(n) / 360)}"),

    F("初中", "圆", "圆锥侧面积与全面积",
      "S侧 = πrl；S全 = πrl + πr²",
      "l 为母线长（圆锥展开成扇形的半径），r 为底面半径。母线 l = √(r² + h²)。",
      {"r": "底面半径", "l": "母线长"},
      lambda r, l: f"侧面积 = {fmt(math.pi * float(r) * float(l))}，"
                   f"全面积 = {fmt(math.pi * float(r) * float(l) + math.pi * float(r) ** 2)}"),

    F("初中", "圆", "三角形内切圆半径", "r = 2S / (a + b + c)",
      "内切圆用『等面积法』推出：S = ½·r·周长。输入三边即可算 S 和 r。",
      {"a": "边 1", "b": "边 2", "c": "边 3"},
      _inradius),

    F("初中", "圆", "直角三角形内切圆半径", "r = (a + b − c) / 2",
      "a、b 为两直角边，c 为斜边。比一般三角形更简洁。",
      {"a": "直角边 1", "b": "直角边 2", "c": "斜边"},
      lambda a, b, c: f"内切圆半径 r = ({fmt(a)}+{fmt(b)}−{fmt(c)})÷2 = {fmt((a + b - c) / 2)}"),

    F("初中", "圆", "圆内接四边形",
      "对角互补，且任何一个外角等于内对角",
      "圆内接四边形 ∠A+∠C = 180°，∠B+∠D = 180°。",
      None, None),

    F("初中", "圆", "切割线定理（圆幂定理）",
      "切线长² = 割线全长 × 割线的外部段",
      "从圆外一点引切线和割线：PA² = PB·PC。相交弦定理是它过圆内的特例。",
      {"b": "割线全长", "c": "割线外部段"},
      lambda b, c: f"切线长 = √({fmt(b)}×{fmt(c)}) = {fmt(math.sqrt(float(b * c)))}"),

    # ------------------------ 三角函数 ------------------------
    F("初中", "三角函数", "锐角三角函数定义",
      "sinA = 对边/斜边，cosA = 邻边/斜边，tanA = 对边/邻边",
      "只在直角三角形中定义（初中阶段）。sinA、cosA、tanA 都是比值，无单位。",
      None, None),

    F("初中", "三角函数", "特殊角三角函数值", None,
      "必须背熟的数值表：",
      None,
      lambda: ("sin：30° = 1/2，45° = √2/2 ≈ 0.707，60° = √3/2 ≈ 0.866\n"
               "cos：30° = √3/2，45° = √2/2，60° = 1/2\n"
               "tan：30° = √3/3 ≈ 0.577，45° = 1，60° = √3 ≈ 1.732\n"
               "规律：30° 与 60° 互为余角，sin30° = cos60°")),

    F("初中", "三角函数", "同角三角函数关系", "sin²A + cos²A = 1；tanA = sinA / cosA",
      "同一个角的正弦平方加余弦平方恒等于 1。已知一个三角函数值可求其余两个。",
      {"A": "角 A 的度数，如 37"},
      lambda A: f"sin²A+cos²A = {fmt(math.sin(rad(A)) ** 2 + math.cos(rad(A)) ** 2)}（应等于 1），"
                f"tanA = {fmt(math.tan(rad(A)))}"),

    # ------------------------ 统计与概率 ------------------------
    F("初中", "统计与概率", "加权平均数", "x̄ = (x1f1 + x2f2 + … + xkfk) / (f1 + f2 + … + fk)",
      "权重不同的平均数：各组值乘权再除以权的总和。数据相同、权重不同时平均数不同。",
      {"data": "一组数，如 80,90,95", "w": "对应的权，如 3,2,1"},
      lambda data, w: (lambda t: f"加权平均数 = {fmt(t / sum(w))}（权之和 = {fmt(sum(w))}）")
      (sum(x * p for x, p in zip(data, w)))),

    F("初中", "统计与概率", "中位数与众数", None,
      "中位数：从小到大排列后中间的数（偶数个取中间两个的平均）。"
      "众数：出现次数最多的数，可能不止一个。",
      {"data": "一组数，如 3,5,8,5"},
      lambda data: f"中位数 = {fmt(median(data))}，众数 = {'、'.join(fmt(x) for x in mode(data))}"),

    F("初中", "统计与概率", "方差与标准差",
      "S² = (1/n)·[(x1−x̄)² + … + (xn−x̄)²]，标准差 = √S²",
      "方差衡量数据波动大小：方差越小越稳定。标准差与原数据同单位，更直观。",
      {"data": "一组数，如 4,6,8,6"},
      lambda data: f"方差 S² = {fmt(variance(data))}，标准差 = {fmt(math.sqrt(float(variance(data))))}"),

    F("初中", "统计与概率", "频率与概率", "频率 = 频数 ÷ 总次数",
      "大量重复试验中，频率稳定在概率附近。频率是实验值，概率是理论值。",
      {"m": "频数（事件发生次数）", "n": "总次数"},
      lambda m, n: f"频率 = {fmt(m)}/{fmt(n)} = {fmt(m / n)} = {fmt(m / n * 100)}%"),

    F("初中", "统计与概率", "古典概型（等可能事件概率）",
      "P(A) = 事件 A 包含的结果数 m ÷ 所有等可能结果数 n",
      "所有结果等可能时适用。如掷骰子掷出偶数：m=3，n=6，P=1/2。",
      {"m": "有利结果数", "n": "全部结果数"},
      lambda m, n: f"P(A) = {fmt(m)}/{fmt(n)} = {fmt(m / n)}"),
]

# ------------------------ 高中部分专用小工具 ------------------------

def _log_rules(a, x, y):
    fa = float(a)
    if fa <= 0 or fa == 1 or float(x) <= 0 or float(y) <= 0:
        return "要求 a > 0 且 a ≠ 1，真数 x、y > 0"
    return (f"log_a(xy) = {fmt(logb(a, x * y))}；log_a(x)+log_a(y) = {fmt(logb(a, x) + logb(a, y))}，两式相等；"
            f"log_a(x³) = 3·log_a(x) = {fmt(3 * logb(a, x))}")


def _induction(a):
    t = rad(a)
    return (f"α = {fmt(a)}° 时：\n"
            f"sinα = {fmt(math.sin(t))}；sin(180°−α) = {fmt(math.sin(math.pi - t))}（相等）；"
            f"sin(180°+α) = {fmt(math.sin(math.pi + t))}（相反数）；sin(−α) = {fmt(math.sin(-t))}（相反数）；\n"
            f"cosα = {fmt(math.cos(t))}；cos(180°−α) = {fmt(math.cos(math.pi - t))}（相反数）；"
            f"sin(90°−α) = {fmt(math.cos(t))}（正弦变余弦）")


def _tan_sum(a, b):
    ta, tb = math.tan(rad(a)), math.tan(rad(b))
    den = 1 - ta * tb
    if abs(den) < 1e-12:
        return "1 − tanα·tanβ ≈ 0，tan(α+β) 不存在（α+β 接近 90°）"
    return f"tan(α+β) = (tanα+tanβ)/(1−tanαtanβ) = {fmt((ta + tb) / den)}"


def _aux(a, b):
    R = math.sqrt(float(a) ** 2 + float(b) ** 2)
    phi = math.degrees(math.atan2(float(b), float(a)))
    x = math.radians(30)
    lhs = float(a) * math.sin(x) + float(b) * math.cos(x)
    rhs = R * math.sin(x + math.radians(phi))
    return (f"√(a²+b²) = {fmt(R)}，φ = {fmt(phi)}°（tanφ = b/a，φ 所在象限由 a、b 符号决定）；"
            f"验证 x = 30°：a·sinx + b·cosx = {fmt(lhs)}，R·sin(x+φ) = {fmt(rhs)}，一致")


def _binom_coeffs(n):
    n = int(n)
    if n < 0 or n > 20:
        return "演示只支持 0 ≤ n ≤ 20"
    coeffs = [int(C(n, k)) for k in range(n + 1)]
    return (f"(a+b)^{n} 展开的各项二项式系数：{'，'.join(str(c) for c in coeffs)}；"
            f"系数之和 = {sum(coeffs)}（= 2^{n}）")


def _hypergeom(N, M, n, k):
    den = C(N, n)
    if den == 0:
        return "参数不合法（要求 0 ≤ n ≤ N，0 ≤ M ≤ N）"
    v = C(M, k) * C(N - M, n - k) / den
    return (f"P(X = {fmt(k)}) = C({int(M)},{int(k)})·C({int(N - M)},{int(n - k)}) ÷ "
            f"C({int(N)},{int(n)}) = {fmt(v)}")


def _chi2(a, b, c, d):
    n = a + b + c + d
    den = (a + b) * (c + d) * (a + c) * (b + d)
    if den == 0:
        return "2×2 列联表中不能有某行或某列全为 0"
    v = n * (a * d - b * c) ** 2 / den
    tip = ("，≥ 3.841：有 95% 把握认为两变量有关联；≥ 6.635：有 99% 把握"
           if float(v) >= 3.841 else "，小于 3.841：没有 95% 把握认为有关联")
    return f"χ² = {fmt(v)}{tip}"


def _vec_angle(x1, y1, x2, y2):
    dot = x1 * x2 + y1 * y2
    m1 = math.sqrt(float(x1 * x1 + y1 * y1))
    m2 = math.sqrt(float(x2 * x2 + y2 * y2))
    if m1 == 0 or m2 == 0:
        return "向量不能是零向量"
    c = max(-1.0, min(1.0, dot / (m1 * m2)))
    return f"a·b = {fmt(dot)}，cosθ = {c:.6f}，夹角 θ = {fmt(math.degrees(math.acos(c)))}°"


def _tangent_sin(x0):
    fx = math.sin(float(x0))
    k = math.cos(float(x0))
    return (f"y = sin x 在 x0 = {fmt(x0)} 处：f(x0) = {fmt(fx)}，"
            f"切线斜率 f′(x0) = cos(x0) = {fmt(k)}，切线方程 y = {fmt(k)}·(x − {fmt(x0)}) + {fmt(fx)}")


def _line_circle(r, d):
    dd, rr = float(d), float(r)
    if dd < rr:
        return (f"d < r → 直线与圆相交（两个公共点）；"
                f"弦长 = 2√(r²−d²) = {fmt(2 * math.sqrt(rr ** 2 - dd ** 2))}")
    if dd == rr:
        return "d = r → 直线与圆相切（一个公共点，即切点）"
    return "d > r → 直线与圆相离（无公共点）"


def _circle_circle(r1, r2, d):
    r1f, r2f, df = float(r1), float(r2), float(d)
    hi, lo = r1f + r2f, abs(r1f - r2f)
    if df > hi:
        rel = "外离（无公共点）"
    elif df == hi:
        rel = "外切（1 个公共点）"
    elif df > lo:
        rel = "相交（2 个公共点）"
    elif df == lo:
        rel = "内切（1 个公共点）"
    else:
        rel = "内含（无公共点）"
    return f"d = {fmt(d)}，r1+r2 = {fmt(hi)}，|r1−r2| = {fmt(lo)} → {rel}"


def _pt_line_dist(x0, y0, A, B, c0):
    den = math.sqrt(float(A * A + B * B))
    if den == 0:
        return "A、B 不能同时为 0"
    return f"d = |A·x0 + B·y0 + C| / √(A²+B²) = {fmt(abs(float(A * x0 + B * y0 + c0)) / den)}"


SENIOR = [
    # ------------------------ 集合与函数 ------------------------
    F("高中", "集合与函数", "容斥原理", "|A∪B| = |A| + |B| − |A∩B|",
      "求并集元素个数。三元：|A∪B∪C| = |A|+|B|+|C| − |A∩B|−|B∩C|−|A∩C| + |A∩B∩C|。",
      {"a": "|A|", "b": "|B|", "ab": "|A∩B|"},
      lambda a, b, ab: f"|A∪B| = {fmt(a)}+{fmt(b)}−{fmt(ab)} = {fmt(a + b - ab)}"),

    F("高中", "集合与函数", "集合的子集个数", "含 n 个元素的集合有 2ⁿ 个子集",
      "其中真子集 2ⁿ−1 个，非空真子集 2ⁿ−2 个。如 {1,2,3} 有 8 个子集。",
      {"n": "元素个数 n"},
      lambda n: f"子集总数 = 2^{fmt(n)} = {fmt(2 ** n)}"),

    F("高中", "集合与函数", "指数运算法则",
      "a^m · a^n = a^(m+n)；(a^m)^n = a^(m·n)；(ab)^n = a^n·b^n；a^m ÷ a^n = a^(m−n)",
      "指数运算四条基本法则，正负指数、分数指数均适用（底数取正）。",
      {"a": "底数 a（>0）", "m": "指数 m", "n": "指数 n"},
      lambda a, m, n: f"a^m·a^n = {fmt(a ** (m + n))}；(a^m)^n = {fmt((a ** m) ** n)}"
                      f" = a^(m·n) = {fmt(a ** (m * n))}，两条法则一致"),

    F("高中", "集合与函数", "对数运算法则",
      "log_a(MN) = log_a M + log_a N；log_a(M/N) = log_a M − log_a N；log_a(Mⁿ) = n·log_a M",
      "对数把乘除变成加减、乘方变成系数。注意：真数必须大于 0。",
      {"a": "底数 a（>0 且 ≠1）", "x": "真数 M（>0）", "y": "真数 N（>0）"},
      _log_rules),

    F("高中", "集合与函数", "换底公式", "log_a b = log_c b / log_c a（常用 ln：log_a b = ln b / ln a）",
      "把任意底的对数化成自然对数或常用对数计算。推论：log_a b = 1 / log_b a。",
      {"a": "底数 a", "b": "真数 b"},
      lambda a, b: f"log_a b = {fmt(logb(a, b))}；用换底公式 ln b/ln a = "
                   f"{fmt(math.log(float(b)) / math.log(float(a)))}，两式相等"),

    F("高中", "集合与函数", "对数恒等式", "a^(log_a N) = N；log_a aᵏ = k",
      "对数与指数互为逆运算的直接体现。",
      {"a": "底数 a", "N": "真数 N"},
      lambda a, N: f"a^(log_a N) = {fmt(math.pow(float(a), logb(a, N)))}，应等于 N = {fmt(N)}（略有计算误差）"),

    F("高中", "集合与函数", "零点存在性定理",
      "若 f(x) 在 [a, b] 上连续，且 f(a)·f(b) < 0，则在 (a, b) 内至少存在一个零点",
      "判断方程根所在区间的理论基础（只能判断存在，不能确定个数与位置）。",
      None, None),

    # ------------------------ 三角函数与解三角形 ------------------------
    F("高中", "三角函数与解三角形", "同角基本关系式",
      "sin²α + cos²α = 1；tanα = sinα / cosα",
      "同一个角的三个三角函数之间的关系，已知其一可求其余（注意角所在象限定符号）。",
      {"A": "角 α 的度数，如 40"},
      lambda A: f"sin²α+cos²α = {fmt(math.sin(rad(A)) ** 2 + math.cos(rad(A)) ** 2)}（=1），"
                f"tanα = {fmt(math.tan(rad(A)))}"),

    F("高中", "三角函数与解三角形", "诱导公式", None,
      "口诀：奇变偶不变，符号看象限（k·90°±α，k 为奇数时函数名改变）。常用五组：\n"
      "sin(180°−α) = sinα；cos(180°−α) = −cosα\n"
      "sin(180°+α) = −sinα；cos(180°+α) = −cosα\n"
      "sin(−α) = −sinα；cos(−α) = cosα\n"
      "sin(90°−α) = cosα；cos(90°−α) = sinα",
      {"a": "角 α 的度数，如 35"},
      _induction),

    F("高中", "三角函数与解三角形", "两角和与差·正弦",
      "sin(α±β) = sinα·cosβ ± cosα·sinβ",
      "展开公式。配合降幂、辅助角公式化简是高考必考。",
      {"a": "角 α 度数", "b": "角 β 度数"},
      lambda a, b: f"sin(α+β) = {fmt(math.sin(rad(a) + rad(b)))}；"
                   f"sinα·cosβ + cosα·sinβ = {fmt(math.sin(rad(a)) * math.cos(rad(b)) + math.cos(rad(a)) * math.sin(rad(b)))}，一致"),

    F("高中", "三角函数与解三角形", "两角和与差·余弦",
      "cos(α±β) = cosα·cosβ ∓ sinα·sinβ",
      "注意与正弦公式符号相反：和角用减号。cos75° = cos(45°+30°) 常用于求特殊值。",
      {"a": "角 α 度数", "b": "角 β 度数"},
      lambda a, b: f"cos(α+β) = {fmt(math.cos(rad(a) + rad(b)))}；"
                   f"cosα·cosβ − sinα·sinβ = {fmt(math.cos(rad(a)) * math.cos(rad(b)) - math.sin(rad(a)) * math.sin(rad(b)))}，一致"),

    F("高中", "三角函数与解三角形", "两角和与差·正切",
      "tan(α±β) = (tanα ± tanβ) / (1 ∓ tanα·tanβ)",
      "分母为 0 时 tan(α±β) 不存在（α±β = 90°）。",
      {"a": "角 α 度数", "b": "角 β 度数"},
      _tan_sum),

    F("高中", "三角函数与解三角形", "二倍角公式",
      "sin2α = 2sinα·cosα；cos2α = cos²α − sin²α = 2cos²α − 1 = 1 − 2sin²α；tan2α = 2tanα / (1 − tan²α)",
      "余弦二倍角有三种形式，按需选用；与降幂公式互为变形。",
      {"a": "角 α 度数"},
      lambda a: f"sin2α = {fmt(2 * math.sin(rad(a)) * math.cos(rad(a)))}；"
                f"cos2α = {fmt(math.cos(2 * rad(a)))} = 2cos²α−1 = {fmt(2 * math.cos(rad(a)) ** 2 - 1)}，一致"),

    F("高中", "三角函数与解三角形", "降幂公式（升幂公式）",
      "sin²α = (1 − cos2α) / 2；cos²α = (1 + cos2α) / 2",
      "把二次降为一次，是三角化简求值中最常用的一步（由余弦二倍角变形而来）。",
      {"a": "角 α 度数"},
      lambda a: f"sin²α = {fmt(math.sin(rad(a)) ** 2)}；(1−cos2α)/2 = {fmt((1 - math.cos(2 * rad(a))) / 2)}，一致"),

    F("高中", "三角函数与解三角形", "半角公式",
      "sin(α/2) = ±√((1 − cosα)/2)；cos(α/2) = ±√((1 + cosα)/2)；tan(α/2) = (1 − cosα)/sinα",
      "符号由 α/2 所在象限决定。第三条（无歧义形式）最常用。",
      {"a": "角 α 度数（0° ～ 180°）"},
      lambda a: f"sin(α/2) = {fmt(math.sqrt((1 - math.cos(rad(a))) / 2))}（α 在 0°～180° 时取正），"
                f"tan(α/2) = (1−cosα)/sinα = {fmt((1 - math.cos(rad(a))) / math.sin(rad(a)))}"),

    F("高中", "三角函数与解三角形", "辅助角公式",
      "a·sinx + b·cosx = √(a²+b²) · sin(x + φ)，其中 tanφ = b/a",
      "合并同类三角函数，用于求振幅、最值和周期。R = √(a²+b²) 就是振幅。",
      {"a": "sinx 的系数 a", "b": "cosx 的系数 b"},
      _aux),

    F("高中", "三角函数与解三角形", "积化和差",
      "sinα·cosβ = ½[sin(α+β) + sin(α−β)]；cosα·cosβ = ½[cos(α+β) + cos(α−β)]；sinα·sinβ = −½[cos(α+β) − cos(α−β)]",
      "乘积变和差，注意正弦乘正弦前面有负号。",
      {"a": "角 α 度数", "b": "角 β 度数"},
      lambda a, b: f"2·sinα·cosβ = {fmt(2 * math.sin(rad(a)) * math.cos(rad(b)))}；"
                   f"sin(α+β)+sin(α−β) = {fmt(math.sin(rad(a) + rad(b)) + math.sin(rad(a) - rad(b)))}，一致"),

    F("高中", "三角函数与解三角形", "和差化积",
      "sinα + sinβ = 2·sin((α+β)/2)·cos((α−β)/2)；sinα − sinβ = 2·cos((α+β)/2)·sin((α−β)/2)",
      "和差变乘积。记忆要点：正弦和差取 sin、cos，余弦和差全 cos。",
      {"a": "角 α 度数", "b": "角 β 度数"},
      lambda a, b: f"sinα+sinβ = {fmt(math.sin(rad(a)) + math.sin(rad(b)))}；"
                   f"2sin((α+β)/2)cos((α−β)/2) = {fmt(2 * math.sin((rad(a) + rad(b)) / 2) * math.cos((rad(a) - rad(b)) / 2))}，一致"),

    F("高中", "三角函数与解三角形", "正弦定理",
      "a / sinA = b / sinB = c / sinC = 2R（R 为外接圆半径）",
      "已知两角任一边求其余，或已知两边及其中一边的对角。边角对应不能错位。",
      {"a": "已知边 a", "A": "a 的对角 A 度数", "b": "另一角 B 度数"},
      lambda a, A, b: f"角 B 所对边 = a·sinB / sinA = {fmt(float(a) * math.sin(rad(b)) / math.sin(rad(A)))}"),

    F("高中", "三角函数与解三角形", "余弦定理",
      "a² = b² + c² − 2bc·cosA",
      "已知两边及夹角求第三边；变形 cosA = (b²+c²−a²)/(2bc) 用于求角、判断三角形形状。",
      {"b": "边 b", "c": "边 c", "A": "夹角 A 度数"},
      lambda b, c, A: f"a = √(b²+c²−2bc·cosA) = {fmt(math.sqrt(float(b * b + c * c - 2 * b * c * math.cos(rad(A)))))}"),

    F("高中", "三角函数与解三角形", "三角形面积公式",
      "S = ½·a·b·sinC（C 为 a、b 的夹角）",
      "另一常用形式：S = ½·a·h。与正余弦定理联立是解三角形大题的固定套路。",
      {"a": "边 a", "b": "边 b", "C": "夹角 C 度数"},
      lambda a, b, C: f"S = ½·{fmt(a)}·{fmt(b)}·sin{fmt(C)}° = {fmt(0.5 * float(a) * float(b) * math.sin(rad(C)))}"),

    F("高中", "三角函数与解三角形", "海伦公式",
      "S = √(p(p−a)(p−b)(p−c))，其中 p = (a+b+c)/2（半周长）",
      "已知三边直接求面积，不需要高。初中内切圆公式 r = S/p 也常配合使用。",
      {"a": "边 a", "b": "边 b", "c": "边 c"},
      _heron_str),

    # ------------------------ 数列 ------------------------
    F("高中", "数列", "等差数列通项公式", "aₙ = a₁ + (n − 1)d",
      "d 为公差。变体：aₙ = aₘ + (n − m)d（知任意两项可求）。",
      {"a1": "首项 a1", "d": "公差 d", "n": "项数 n"},
      lambda a1, d, n: f"aₙ = {fmt(a1)} + ({fmt(n)}−1)×{fmt(d)} = {fmt(a1 + (n - 1) * d)}"),

    F("高中", "数列", "等差中项", "2b = a + c（b = (a + c)/2）",
      "a、b、c 成等差 ⇔ b 是 a 与 c 的等差中项。三个数成等差常设中间项为 x，两边为 x−d、x+d。",
      {"a": "首数 a", "c": "末数 c"},
      lambda a, c: f"等差中项 b = ({fmt(a)}+{fmt(c)})/2 = {fmt((a + c) / 2)}"),

    F("高中", "数列", "等差数列前 n 项和",
      "Sₙ = n(a₁ + aₙ)/2 = n·a₁ + n(n−1)d/2",
      "两种形式等价：知道末项用第一种，知道公差用第二种。Sₙ 是 n 的二次函数（无常数项）。",
      {"a1": "首项 a1", "d": "公差 d", "n": "项数 n"},
      lambda a1, d, n: f"Sₙ = n(a₁+aₙ)/2 = {fmt(n * (a1 + (a1 + (n - 1) * d)) / 2)}；"
                       f"n·a₁+n(n−1)d/2 = {fmt(n * a1 + n * (n - 1) * d / 2)}，两式相等"),

    F("高中", "数列", "等差数列常用性质",
      "若 m + n = p + q，则 aₘ + aₙ = aₚ + a_q；特别地 a₁ + aₙ = a₂ + aₙ₋₁ = …",
      "奇数项求和时：S₂ₖ₋₁ = (2k−1)·aₖ（中间项乘项数）。",
      None, None),

    F("高中", "数列", "等比数列通项公式", "aₙ = a₁ · q^(n−1)",
      "q 为公比（q ≠ 0）。变体：aₙ = aₘ · q^(n−m)。",
      {"a1": "首项 a1", "q": "公比 q", "n": "项数 n"},
      lambda a1, q, n: f"aₙ = {fmt(a1)} × {fmt(q)}^({fmt(n)}−1) = {fmt(a1 * q ** (n - 1))}"),

    F("高中", "数列", "等比中项", "b² = a·c（b = ±√(ac)）",
      "a、b、c 成等比 ⇔ b² = ac。注意等比中项有两个值（正负），取符合题意的那个。",
      {"a": "首数 a", "c": "末数 c"},
      lambda a, c: (f"b = ±√({fmt(a * c)}) = ±{fmt(math.sqrt(float(a * c)))}"
                    if float(a * c) >= 0 else "a·c < 0，不存在实数的等比中项")),

    F("高中", "数列", "等比数列前 n 项和",
      "q ≠ 1 时 Sₙ = a₁(1 − qⁿ)/(1 − q)；q = 1 时 Sₙ = n·a₁",
      "高考重点：q = 1 必须单独讨论，漏讨论是最常见失分点。",
      {"a1": "首项 a1", "q": "公比 q", "n": "项数 n"},
      lambda a1, q, n: (f"q = 1：Sₙ = n·a₁ = {fmt(n * a1)}"
                        if q == 1 else f"Sₙ = a₁(1−qⁿ)/(1−q) = {fmt(a1 * (1 - q ** n) / (1 - q))}")),

    F("高中", "数列", "常用数列求和公式",
      "1+2+…+n = n(n+1)/2；1²+…+n² = n(n+1)(2n+1)/6；1³+…+n³ = [n(n+1)/2]²",
      "三条最常用的幂和公式。立方和恰好等于前 n 个数和的平方。",
      {"n": "项数 n"},
      lambda n: f"Σn = {fmt(n * (n + 1) / 2)}；Σn² = {fmt(n * (n + 1) * (2 * n + 1) / 6)}；"
                f"Σn³ = {fmt((n * (n + 1) / 2) ** 2)}"),

    F("高中", "数列", "裂项相消（常用拆分）",
      "1/(n(n+1)) = 1/n − 1/(n+1)；1/((2n−1)(2n+1)) = ½·[1/(2n−1) − 1/(2n+1)]",
      "分母是相邻（或等差）两数乘积时拆成两项之差，求和时中间项成对抵消。",
      None, None),

    # ------------------------ 排列组合与二项式定理 ------------------------
    F("高中", "排列组合与二项式定理", "排列数公式",
      "A(n, m) = n! / (n − m)!（n ≥ m）",
      "从 n 个不同元素取出 m 个排成一列的方法数。全排列 A(n,n) = n!。",
      {"n": "元素总数 n", "m": "取出个数 m"},
      lambda n, m: f"A({fmt(n)}, {fmt(m)}) = {fmt(Perm(n, m))}"),

    F("高中", "排列组合与二项式定理", "组合数公式",
      "C(n, m) = n! / (m!(n − m)!) = A(n, m) / m!",
      "只取不排用组合。组合与排列的关系：排列数 = 组合数 × m!。",
      {"n": "元素总数 n", "m": "取出个数 m"},
      lambda n, m: f"C({fmt(n)}, {fmt(m)}) = {fmt(C(n, m))}"),

    F("高中", "排列组合与二项式定理", "组合数性质①（对称性）",
      "C(n, m) = C(n, n − m)；C(n, 0) = C(n, n) = 1",
      "取 m 个与留 n−m 个一一对应。化简计算常用：C(100, 98) = C(100, 2)。",
      {"n": "n", "m": "m"},
      lambda n, m: f"C({fmt(n)},{fmt(m)}) = {fmt(C(n, m))}，C(n, n−m) = {fmt(C(n, n - m))}，相等"),

    F("高中", "排列组合与二项式定理", "组合数性质②（帕斯卡恒等式）",
      "C(n, m) + C(n, m+1) = C(n+1, m+1)",
      "按是否含某个特定元素分类推导。杨辉三角中每个数等于肩上两数之和，即此式。",
      {"n": "n", "m": "m"},
      lambda n, m: f"C({fmt(n)},{fmt(m)}) + C({fmt(n)},{fmt(m + 1)}) = {fmt(C(n, m) + C(n, m + 1))}；"
                   f"C(n+1, m+1) = {fmt(C(n + 1, m + 1))}，相等"),

    F("高中", "排列组合与二项式定理", "二项式定理",
      "(a + b)ⁿ = C(n,0)aⁿ + C(n,1)aⁿ⁻¹b + … + C(n,k)aⁿ⁻ᵏbᵏ + … + C(n,n)bⁿ",
      "把 (a+b)ⁿ 展开成 n+1 项，各项系数就是杨辉三角第 n 行。",
      {"n": "指数 n（0 ～ 20）"},
      _binom_coeffs),

    F("高中", "排列组合与二项式定理", "二项式定理通项公式",
      "T(k+1) = C(n, k) · aⁿ⁻ᵏ · bᵏ（k = 0, 1, …, n）",
      "求特定项（常数项、有理项、系数最大项）的关键：写通项，设条件，解 k。",
      {"n": "指数 n", "k": "第 k+1 项的 k"},
      lambda n, k: f"T({fmt(k)}+1) 的系数 C({fmt(n)},{fmt(k)}) = {fmt(C(n, k))}，"
                   f"该项为 C(n,{fmt(k)})·a^{fmt(n)}⁻{fmt(k)}·b^{fmt(k)}"),

    F("高中", "排列组合与二项式定理", "二项式系数的性质",
      "各项系数和 = 2ⁿ；奇数项系数和 = 偶数项系数和 = 2ⁿ⁻¹；系数关于中间对称（C(n,k) = C(n,n−k)）",
      "赋值法：令 a = b = 1 得系数和；令 a = 1、b = −1 得奇偶项差。",
      {"n": "指数 n（0 ～ 20）"},
      lambda n: f"系数和 = {fmt(2 ** n)}；验证 ΣC(n,k) = {fmt(sum(C(int(n), k) for k in range(int(n) + 1)))}，一致"),

    # ------------------------ 概率与统计 ------------------------
    F("高中", "概率与统计", "互斥事件的加法公式", "P(A∪B) = P(A) + P(B)（A、B 互斥）",
      "两事件不能同时发生时才可直接相加；不互斥时要减去 P(A∩B)。",
      {"p1": "P(A)", "p2": "P(B)"},
      lambda p1, p2: (f"P(A∪B) = {fmt(p1 + p2)}"
                      + ("（注意：和超过 1，说明这两事件不互斥，不能直接相加）" if float(p1 + p2) > 1 else ""))),

    F("高中", "概率与统计", "对立事件", "P(Ā) = 1 − P(A)",
      "A 与 Ā 必有一个发生且不同时发生。正面难算时算反面（至少一个 → 1 − 都不）。",
      {"p": "P(A)"},
      lambda p: f"P(Ā) = 1 − {fmt(p)} = {fmt(1 - p)}"),

    F("高中", "概率与统计", "独立事件同时发生", "P(AB) = P(A)·P(B)（A、B 相互独立）",
      "独立 = 一个发生不影响另一个的概率。n 个独立事件同时发生概率连乘。",
      {"p1": "P(A)", "p2": "P(B)"},
      lambda p1, p2: f"P(AB) = {fmt(p1)}×{fmt(p2)} = {fmt(p1 * p2)}"),

    F("高中", "概率与统计", "条件概率", "P(A|B) = P(AB) / P(B)（P(B) > 0）",
      "在 B 已发生的条件下 A 发生的概率。读作 P(A|B)，分母是条件事件的概率。",
      {"pab": "P(AB)", "pb": "P(B)"},
      lambda pab, pb: f"P(A|B) = {fmt(pab)}/{fmt(pb)} = {fmt(pab / pb)}"),

    F("高中", "概率与统计", "概率乘法公式", "P(AB) = P(A)·P(B|A)",
      "条件概率公式的变形：两事件同时发生 = 先 A 后（A 发生下）B。",
      {"pa": "P(A)", "pba": "P(B|A)"},
      lambda pa, pba: f"P(AB) = {fmt(pa)}×{fmt(pba)} = {fmt(pa * pba)}"),

    F("高中", "概率与统计", "全概率公式",
      "P(B) = P(A₁)·P(B|A₁) + P(A₂)·P(B|A₂) + …",
      "按样本空间的一个划分（A₁、A₂ 互斥且并集为全集）分情况算总概率。",
      {"pa1": "P(A₁)", "pa2": "P(A₂)", "pb1": "P(B|A₁)", "pb2": "P(B|A₂)"},
      lambda pa1, pa2, pb1, pb2: f"P(B) = {fmt(pa1)}×{fmt(pb1)} + {fmt(pa2)}×{fmt(pb2)} = {fmt(pa1 * pb1 + pa2 * pb2)}"),

    F("高中", "概率与统计", "贝叶斯公式",
      "P(A₁|B) = P(A₁)·P(B|A₁) / P(B)",
      "已知结果反推原因。分母 P(B) 用全概率公式展开。",
      {"pa1": "P(A₁)", "pa2": "P(A₂)", "pb1": "P(B|A₁)", "pb2": "P(B|A₂)"},
      lambda pa1, pa2, pb1, pb2: (lambda pb: f"P(A₁|B) = {fmt(pa1 * pb1)} ÷ {fmt(pb)} = {fmt(pa1 * pb1 / pb)}")
      (pa1 * pb1 + pa2 * pb2)),

    F("高中", "概率与统计", "n 次独立重复试验（二项分布）",
      "P(X = k) = C(n, k) · pᵏ · (1 − p)ⁿ⁻ᵏ",
      "独立重复 n 次恰好成功 k 次的概率，X ~ B(n, p)。",
      {"n": "试验次数 n", "p": "单次成功概率 p", "k": "成功次数 k"},
      lambda n, p, k: f"P(X = {fmt(k)}) = {fmt(float(C(n, k)) * float(p) ** int(k) * (1 - float(p)) ** (int(n) - int(k)))}"),

    F("高中", "概率与统计", "超几何分布",
      "P(X = k) = C(M, k) · C(N−M, n−k) / C(N, n)",
      "不放回抽样问题：N 个中 M 个是目标，抽 n 个恰好 k 个目标。与二项分布的区别是不放回。",
      {"N": "总数 N", "M": "目标个数 M", "n": "抽取个数 n", "k": "抽中目标数 k"},
      _hypergeom),

    F("高中", "概率与统计", "离散型随机变量的期望与方差",
      "E(X) = Σ xᵢpᵢ；D(X) = Σ (xᵢ − E(X))²·pᵢ",
      "期望是加权平均，方差衡量取值分散程度。输入取值列表和对应概率。",
      {"xs": "可能取值，如 0,1,2", "ps": "对应概率，如 0.5,0.3,0.2"},
      _exp_var),

    F("高中", "概率与统计", "期望与方差的线性性质",
      "E(aX + b) = a·E(X) + b；D(aX + b) = a²·D(X)",
      "加减 b 不改变方差（平移不影响波动），乘 a 方差乘 a²。两随机变量独立时 E(XY) = E(X)E(Y)。",
      None, None),

    F("高中", "概率与统计", "二项分布的期望与方差",
      "X ~ B(n, p) 时：E(X) = np；D(X) = np(1 − p)",
      "二项分布两件套公式，选择填空高频。",
      {"n": "试验次数 n", "p": "单次成功概率 p"},
      lambda n, p: f"E(X) = {fmt(n)}×{fmt(p)} = {fmt(n * p)}；D(X) = np(1−p) = {fmt(n * p * (1 - p))}"),

    F("高中", "概率与统计", "正态分布与 3σ 原则",
      "X ~ N(μ, σ²)：P(μ−σ < X < μ+σ) ≈ 0.6827；P(μ−2σ < X < μ+2σ) ≈ 0.9545；P(μ−3σ < X < μ+3σ) ≈ 0.9973",
      "正态曲线关于 x = μ 对称，σ 越小越瘦高。对称性：P(X<μ) = 0.5；P(X>μ−σ) = 0.5 + 0.3413。",
      None, None),

    F("高中", "概率与统计", "样本相关系数 r",
      "r = Σ(xᵢ−x̄)(yᵢ−ȳ) / √[Σ(xᵢ−x̄)² · Σ(yᵢ−ȳ)²]",
      "|r| ≤ 1；|r| 越接近 1 线性相关越强，r > 0 正相关、r < 0 负相关。",
      {"x": "第一组数，如 1,2,3,4,5", "y": "第二组数（个数相同），如 2,4,5,4,5"},
      _corr),

    F("高中", "概率与统计", "回归直线方程",
      "ŷ = b̂x + â，其中 b̂ = Σ(xᵢ−x̄)(yᵢ−ȳ) / Σ(xᵢ−x̄)²，â = ȳ − b̂·x̄",
      "回归直线必过样本中心点 (x̄, ȳ)，这是检验与速算的关键。",
      {"x": "第一组数，如 1,2,3,4,5", "y": "第二组数（个数相同），如 2,4,5,4,5"},
      _regress),

    F("高中", "概率与统计", "独立性检验（χ² 统计量）",
      "χ² = n(ad − bc)² / [(a+b)(c+d)(a+c)(b+d)]",
      "2×2 列联表：n = a+b+c+d。χ² 越大越有把握认为两变量有关联。",
      {"a": "列联表 a", "b": "列联表 b", "c": "列联表 c", "d": "列联表 d"},
      _chi2),

    # ------------------------ 平面向量与复数 ------------------------
    F("高中", "平面向量与复数", "平面向量数量积",
      "a·b = |a|·|b|·cosθ = x₁x₂ + y₁y₂",
      "定义式（几何）与坐标式（代数）两条都要会。求模、夹角、判垂直全靠它。",
      {"x1": "a 的横坐标", "y1": "a 的纵坐标", "x2": "b 的横坐标", "y2": "b 的纵坐标"},
      lambda x1, y1, x2, y2: f"a·b = {fmt(x1)}×{fmt(x2)} + {fmt(y1)}×{fmt(y2)} = {fmt(x1 * x2 + y1 * y2)}"),

    F("高中", "平面向量与复数", "向量的模", "|a| = √(x² + y²)；|a| = √(a·a)",
      "模的平方等于数量积的平方：|a|² = a·a。求模先平方再开方。",
      {"x": "横坐标 x", "y": "纵坐标 y"},
      lambda x, y: f"|a| = √({fmt(x * x + y * y)}) = {fmt(math.sqrt(float(x * x + y * y)))}"),

    F("高中", "平面向量与复数", "向量夹角公式",
      "cosθ = a·b / (|a|·|b|)",
      "θ ∈ [0°, 180°]。cosθ > 0 锐角、= 0 垂直、< 0 钝角。",
      {"x1": "a 的横坐标", "y1": "a 的纵坐标", "x2": "b 的横坐标", "y2": "b 的纵坐标"},
      _vec_angle),

    F("高中", "平面向量与复数", "向量平行与垂直的充要条件",
      "a ∥ b ⇔ x₁y₂ − x₂y₁ = 0；a ⊥ b ⇔ x₁x₂ + y₁y₂ = 0",
      "平行用叉减（系数成比例），垂直用点加。坐标法判定是高考小题常客。",
      {"x1": "a 的横坐标", "y1": "a 的纵坐标", "x2": "b 的横坐标", "y2": "b 的纵坐标"},
      lambda x1, y1, x2, y2: f"平行判别值 x₁y₂−x₂y₁ = {fmt(x1 * y2 - x2 * y1)}（=0 则平行）；"
                             f"垂直判别值 x₁x₂+y₁y₂ = {fmt(x1 * x2 + y1 * y2)}（=0 则垂直）"),

    F("高中", "平面向量与复数", "模的平方与极化恒等式",
      "|a + b|² = |a|² + |b|² + 2a·b；|a − b|² = |a|² + |b|² − 2a·b",
      "两式相减得 a·b = ¼(|a+b|² − |a−b|²)。求 |a±b| 的标准套路：先平方再展开。",
      None, None),

    F("高中", "平面向量与复数", "复数的除法",
      "(a + bi) / (c + di) = (ac + bd)/(c² + d²) + (bc − ad)/(c² + d²)·i",
      "分子分母同乘共轭 (c − di) 即得。除法结果仍是 a′ + b′i 的标准形式。",
      {"a": "实部 a", "b": "虚部系数 b", "c": "分母实部 c", "d": "分母虚部系数 d"},
      lambda a, b, c, d: (lambda den: f"商 = {fmt((a * c + b * d) / den)} + ({fmt((b * c - a * d) / den)})i，"
                                      f"即 {fmt((a * c + b * d) / den)} + {fmt((b * c - a * d) / den)}i")
      (c * c + d * d)),

    F("高中", "平面向量与复数", "复数的模与共轭",
      "|z| = √(a² + b²)；z·z̄ = |z|²；z̄ = a − bi",
      "共轭复数实部相同、虚部相反；z 为实数 ⇔ b = 0，为纯虚数 ⇔ a = 0 且 b ≠ 0。",
      {"a": "实部 a", "b": "虚部系数 b"},
      lambda a, b: f"|z| = {fmt(math.sqrt(float(a * a + b * b)))}；z·z̄ = {fmt(a * a + b * b)}，两值相等"),

    # ------------------------ 立体几何 ------------------------
    F("高中", "立体几何", "柱体体积", "V = S · h（底面积 × 高）",
      "对棱柱、圆柱通用。斜柱体（斜棱柱）也成立：用垂直于底面的高。",
      {"S": "底面积 S", "h": "高 h"},
      lambda S, h: f"V = {fmt(S)}×{fmt(h)} = {fmt(S * h)}"),

    F("高中", "立体几何", "锥体体积", "V = S · h / 3",
      "棱锥、圆锥通用：等底等高的锥体是柱体的 1/3。",
      {"S": "底面积 S", "h": "高 h"},
      lambda S, h: f"V = {fmt(S)}×{fmt(h)}/3 = {fmt(S * h / 3)}"),

    F("高中", "立体几何", "台体体积", "V = (S + S′ + √(S·S′)) · h / 3",
      "棱台、圆台通用：上下底面积 S′、S 与它们的比例中项 √(SS′) 各占 1/3。可由锥体公式截出。",
      {"S1": "上底面积 S′", "S2": "下底面积 S", "h": "高 h"},
      lambda S1, S2, h: f"V = ({fmt(S1)}+{fmt(S2)}+√({fmt(S1 * S2)}))×{fmt(h)}/3 = "
                        f"{fmt((S1 + S2 + math.sqrt(float(S1 * S2))) * h / 3)}"),

    F("高中", "立体几何", "球的体积与表面积",
      "V = (4/3)πR³；S = 4πR²",
      "高考最常用两条球公式。已知表面积求体积：先由 S = 4πR² 解出 R。",
      {"R": "球半径 R"},
      lambda R: f"V = (4/3)πR³ = {fmt(4 / 3 * math.pi * float(R) ** 3)}；S = 4πR² = {fmt(4 * math.pi * float(R) ** 2)}"),

    F("高中", "立体几何", "球的截面", "截面圆半径 r = √(R² − d²)（d 为球心到截面的距离）",
      "过球心的截面是大圆（r = R）。外接球问题常设球心到截面距离 d 建方程。",
      {"R": "球半径 R", "d": "球心到截面距离 d"},
      lambda R, d: (f"截面圆半径 r = √(R²−d²) = {fmt(math.sqrt(float(R * R - d * d)))}"
                    if float(d) <= float(R) else "d > R，平面与球不相交")),

    # ------------------------ 解析几何 ------------------------
    F("高中", "解析几何", "两点间距离公式",
      "d = √((x₁ − x₂)² + (y₁ − y₂)²)",
      "解析几何最基本公式，勾股定理的坐标化。",
      {"x1": "x₁", "y1": "y₁", "x2": "x₂", "y2": "y₂"},
      lambda x1, y1, x2, y2: f"d = √({fmt((x1 - x2) ** 2 + (y1 - y2) ** 2)}) = "
                             f"{fmt(math.sqrt(float((x1 - x2) ** 2 + (y1 - y2) ** 2)))}"),

    F("高中", "解析几何", "斜率公式",
      "k = (y₁ − y₂) / (x₁ − x₂) = tanα（x₁ ≠ x₂）",
      "倾斜角 α ∈ [0°, 180°)；α = 90° 时斜率不存在。k > 0 上升、k < 0 下降。",
      {"x1": "x₁", "y1": "y₁", "x2": "x₂", "y2": "y₂"},
      lambda x1, y1, x2, y2: (f"k = {fmt((y1 - y2) / (x1 - x2))}"
                              if float(x1) != float(x2) else "x₁ = x₂，直线垂直于 x 轴，斜率不存在")),

    F("高中", "解析几何", "点到直线的距离", "d = |Ax₀ + By₀ + C| / √(A² + B²)",
      "直线 Ax+By+C=0，点 (x₀, y₀)。求三角形高、两平行线距离都靠它。",
      {"x0": "点横坐标 x₀", "y0": "点纵坐标 y₀", "A": "直线系数 A", "B": "直线系数 B", "c0": "直线常数 C"},
      _pt_line_dist),

    F("高中", "解析几何", "两平行线间的距离",
      "d = |C₁ − C₂| / √(A² + B²)",
      "必须先把两直线 x、y 的系数化成完全相同，再代入常数项之差。",
      {"A": "系数 A（两线相同）", "B": "系数 B（两线相同）", "C1": "第一条线的 C₁", "C2": "第二条线的 C₂"},
      lambda A, B, C1, C2: f"d = |{fmt(C1)}−{fmt(C2)}| / √(A²+B²) = {fmt(abs(C1 - C2) / math.sqrt(float(A * A + B * B)))}"),

    F("高中", "解析几何", "三角形重心坐标",
      "G = ( (x₁+x₂+x₃)/3，(y₁+y₂+y₃)/3 )",
      "重心是三条中线的交点，坐标是三顶点坐标的平均。中点坐标公式 (x₁+x₂)/2 是它的特例。",
      {"x1": "x₁", "y1": "y₁", "x2": "x₂", "y2": "y₂", "x3": "x₃", "y3": "y₃"},
      lambda x1, y1, x2, y2, x3, y3: f"重心 = ({fmt((x1 + x2 + x3) / 3)}, {fmt((y1 + y2 + y3) / 3)})"),

    F("高中", "解析几何", "直线方程的五种形式",
      "点斜式：y − y₀ = k(x − x₀)\n斜截式：y = kx + b\n两点式：(y−y₁)/(y₂−y₁) = (x−x₁)/(x₂−x₁)\n"
      "截距式：x/a + y/b = 1（a、b ≠ 0）\n一般式：Ax + By + C = 0（A、B 不同时为 0）",
      "最常用点斜式与斜截式；截距式不能表示过原点及平行坐标轴的直线。",
      None, None),

    F("高中", "解析几何", "圆的两种方程",
      "标准方程：(x − a)² + (y − b)² = r²，圆心 (a, b)、半径 r\n一般方程：x² + y² + Dx + Ey + F = 0，"
      "圆心 (−D/2, −E/2)，半径 = ½√(D² + E² − 4F)",
      "一般方程要求 D²+E²−4F > 0。二元二次方程表示圆 ⇔ x²、y² 系数相同且无 xy 项。",
      None, None),

    F("高中", "解析几何", "直线与圆的位置关系",
      "d < r 相交；d = r 相切；d > r 相离（d 为圆心到直线距离）",
      "相交时弦长 |AB| = 2√(r² − d²)，配合勾股定理（半弦、弦心距、半径）使用。",
      {"r": "圆半径 r", "d": "圆心到直线距离 d"},
      _line_circle),

    F("高中", "解析几何", "圆与圆的位置关系",
      "d > r₁+r₂ 外离；d = r₁+r₂ 外切；|r₁−r₂| < d < r₁+r₂ 相交；d = |r₁−r₂| 内切；d < |r₁−r₂| 内含",
      "五由 d 与两半径和、差比较，五种子情况一个不漏。",
      {"r1": "半径 r₁", "r2": "半径 r₂", "d": "圆心距 d"},
      _circle_circle),

    F("高中", "解析几何", "椭圆的标准方程与性质",
      "x²/a² + y²/b² = 1（a > b > 0，焦点在 x 轴）：c² = a² − b²，离心率 e = c/a ∈ (0, 1)",
      "焦点位置看分母大小：谁大焦点在谁那个轴上。a+c 与 a−c 是到两焦点距离和的关系。",
      {"a": "长半轴 a", "b": "短半轴 b"},
      lambda a, b: (f"c = √(a²−b²) = {fmt(math.sqrt(float(a * a - b * b)))}，"
                    f"离心率 e = c/a = {fmt(math.sqrt(float(a * a - b * b)) / float(a))}（0 < e < 1）"
                    if float(a) > float(b) > 0 else "要求 a > b > 0（焦点在 x 轴的标准方程）")),

    F("高中", "解析几何", "双曲线的标准方程与性质",
      "x²/a² − y²/b² = 1：c² = a² + b²，渐近线 y = ±(b/a)x，离心率 e = c/a > 1",
      "与椭圆的区别：c² = a² + b²（和）。渐近线斜率 = 虚实半轴之比 b/a。",
      {"a": "实半轴 a", "b": "虚半轴 b"},
      lambda a, b: f"c = √(a²+b²) = {fmt(math.sqrt(float(a * a + b * b)))}，e = c/a = "
                   f"{fmt(math.sqrt(float(a * a + b * b)) / float(a))}（>1），渐近线 y = ±({fmt(b / a)})x"),

    F("高中", "解析几何", "抛物线的标准方程",
      "y² = 2px（p > 0）：焦点 (p/2, 0)，准线 x = −p/2",
      "开口另外三个方向对称变化（y²=−2px、x²=2py、x²=−2py）。焦点到准线距离 = p。"
      "通径 = 2p；过焦点的弦 |AB| = x₁ + x₂ + p。",
      {"p": "参数 p（>0）"},
      lambda p: f"焦点 = ({fmt(p / 2)}, 0)，准线 x = −{fmt(p / 2)}，通径长 = 2p = {fmt(2 * p)}"),

    F("高中", "解析几何", "圆锥曲线的弦长公式",
      "|AB| = √(1 + k²) · |x₁ − x₂|（直线 y = kx + m 与曲线交于 A、B）",
      "联立方程用韦达定理得 x₁+x₂、x₁x₂，再代入弦长公式；垂直 x 轴时直接用 |y₁−y₂|。",
      None, None),

    # ------------------------ 导数 ------------------------
    F("高中", "导数", "基本初等函数的导数公式",
      "(xⁿ)′ = n·xⁿ⁻¹；(√x)′ = 1/(2√x)；(1/x)′ = −1/x²\n"
      "(sinx)′ = cosx；(cosx)′ = −sinx；(tanx)′ = 1/cos²x\n"
      "(eˣ)′ = eˣ；(aˣ)′ = aˣ·lna；(lnx)′ = 1/x；(log_a x)′ = 1/(x·lna)",
      "这八条是求导的地基，必须全部背熟。eˣ 求导不变是它最独特的性质。",
      None, None),

    F("高中", "导数", "导数的四则运算法则",
      "(u ± v)′ = u′ ± v′；(uv)′ = u′v + uv′；(u/v)′ = (u′v − uv′)/v²（v ≠ 0）",
      "乘法法则注意是交叉相乘再相加，不是 u′v′；除法分子是下导上不导减上导下不导。",
      None, None),

    F("高中", "导数", "复合函数求导（链式法则）",
      "y = f(g(x)) → y′ = f′(g(x)) · g′(x)",
      "由外向内层层求导再相乘。如 y = sin(2x+1) 的导数 = cos(2x+1)·2。",
      None, None),

    F("高中", "导数", "切线方程",
      "y − y₀ = f′(x₀)·(x − x₀)（在点 (x₀, f(x₀)) 处的切线）",
      "切点在曲线上、斜率就是该点导数值。这里用 y = sin x 演示。",
      {"x0": "切点横坐标 x₀"},
      _tangent_sin),

    F("高中", "导数", "极值与最值的判定",
      "f′(x₀) = 0 且两侧 f′ 变号：左正右负 → 极大值；左负右正 → 极小值",
      "f′ = 0 只是必要条件（如 y = x³ 在 0 处不取极值）。求闭区间最值 = 极值与端点值比较。",
      None, None),
]

FORMULAS = PRIMARY + JUNIOR + SENIOR

STAGE_TITLE = {"小学": "小学（三 ～ 六年级）", "初中": "初中", "高中": "高中"}

HELP_TEXT = """
使用说明
────────────────────────────────────────────
1. 在主菜单选学段 → 选分类 → 选公式，即可查看公式原文与文字说明。
2. 带［可计算］的公式，选 y 后按提示逐个输入数值即可代算。
3. 数值输入支持：
   · 整数/小数：3、2.5
   · 分数：3/4
   · 四则与幂：2*3+4/5、2**10、(1+2)*3
   · 开方与常量：sqrt(2)、abs(-3)、pi、e
   · 一组数（求平均数/方差等）：3,5,8
4. 找不到公式时，主菜单选 4，用关键字搜索（如"面积""正弦""数列"）。
────────────────────────────────────────────
"""


# ----------------------------------------------------------------------
# 三、交互界面
# ----------------------------------------------------------------------

def show_detail(f):
    print("\n" + "=" * 64)
    print(f"【{f['stage']}·{f['cat']}】{f['name']}")
    print("-" * 64)
    if f["expr"]:
        print("公式：")
        print(f["expr"])
        print()
    print("说明：", f["note"])
    if f["calc"]:
        if f["params"]:
            ans = input("\n是否代入数值计算？(y=计算，其他键=返回)：").strip().lower()
            if ans == "y":
                do_calc(f)
        else:
            ans = input("\n是否看数值演示？(y=看，其他键=返回)：").strip().lower()
            if ans == "y":
                do_calc(f)
    print("=" * 64)


def do_calc(f):
    if not f["params"]:
        print("\n▶ 数值演示：")
        print(f["calc"]())
        return
    vals = {}
    for p, tip in f["params"].items():
        while True:
            raw = input(f"请输入 {p}（{tip}；直接回车取消）：").strip()
            if raw == "":
                print("已取消计算。")
                return
            try:
                vals[p] = safe_eval(raw)
                break
            except Exception as e:
                print(f"  × 看不懂这个输入（{e}）。可写 3、2.5、3/4、2*sqrt(3)、pi 等。")
    try:
        out = f["calc"](**vals)
    except ZeroDivisionError:
        print("  × 计算出错：除数不能为 0。")
        return
    except Exception as e:
        print(f"  × 计算出错：{e}")
        return
    print("\n▶ 计算结果：", out)


def browse_cat(stage, cat):
    items = [f for f in FORMULAS if f["stage"] == stage and f["cat"] == cat]
    while True:
        print(f"\n----- {STAGE_TITLE[stage]} · {cat} -----")
        for i, f in enumerate(items, 1):
            if f["calc"] is None:
                tag = "　［性质/法则］"
            elif not f["params"]:
                tag = "　［演示］"
            else:
                tag = "　［可计算］"
            print(f" {i:>2}. {f['name']}{tag}")
        print("  0. 返回上级")
        s = input("请输入公式编号：").strip()
        if s == "0":
            return
        if s.isdigit() and 1 <= int(s) <= len(items):
            show_detail(items[int(s) - 1])
        else:
            print("输入无效，请重试。")


def browse_stage(stage):
    cats = []
    for f in FORMULAS:
        if f["stage"] == stage and f["cat"] not in cats:
            cats.append(f["cat"])
    while True:
        print(f"\n========== {STAGE_TITLE[stage]} ==========")
        for i, c in enumerate(cats, 1):
            n = sum(1 for f in FORMULAS if f["stage"] == stage and f["cat"] == c)
            print(f" {i}. {c}（{n} 条）")
        print(" 0. 返回主菜单")
        s = input("请选择分类：").strip()
        if s == "0":
            return
        if s.isdigit() and 1 <= int(s) <= len(cats):
            browse_cat(stage, cats[int(s) - 1])
        else:
            print("输入无效，请重试。")


def search_formula():
    kw = input("请输入关键字（名称、公式或说明中的任意一段文字）：").strip()
    if not kw:
        return
    hits = [f for f in FORMULAS
            if kw in f["name"] or kw in (f["expr"] or "") or kw in (f["note"] or "")]
    if not hits:
        print("没有找到。试试更短的关键字，比如“面积”“正弦”“数列”“概率”。")
        return
    print(f"\n共找到 {len(hits)} 条：")
    for i, f in enumerate(hits, 1):
        print(f" {i:>2}. [{f['stage']}·{f['cat']}] {f['name']}")
    s = input("请输入编号查看详情（0 返回）：").strip()
    if s.isdigit() and 1 <= int(s) <= len(hits):
        show_detail(hits[int(s) - 1])


def main():
    n = len(FORMULAS)
    n_calc = sum(1 for f in FORMULAS if f["calc"] and f["params"])
    while True:
        print(f"""
========== 数学公式大全（小学三年级 ～ 高中） ==========
共收录 {n} 条公式（其中 {n_calc} 条可直接代入计算）
 1. 小学（三 ～ 六年级）
 2. 初中
 3. 高中
 4. 搜索公式
 5. 使用说明
 0. 退出
=======================================================""")
        s = input("请选择：").strip()
        if s == "0":
            print("再见！")
            return
        if s in ("1", "2", "3"):
            browse_stage({"1": "小学", "2": "初中", "3": "高中"}[s])
        elif s == "4":
            search_formula()
        elif s == "5":
            print(HELP_TEXT)
        else:
            print("输入无效，请输入 0 ～ 5。")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\n再见！")
