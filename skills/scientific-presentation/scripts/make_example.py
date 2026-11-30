"""Build three editable scientific slide layouts around one synthetic heat-flow example."""
import argparse
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

NAVY, BLUE, TEAL, RUST = "123C65", "196899", "087976", "A34428"
INK, GRAY, LIGHT, MINT, PINK, WHITE = "203449", "52687A", "EAF2F7", "E6F4F0", "FAECE5", "FFFFFF"


def rgb(value):
    return RGBColor.from_string(value)


def paint(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)
    shape.line.fill.background()


def rect(slide, x, y, w, h, color, kind=MSO_SHAPE.RECTANGLE):
    shape = slide.shapes.add_shape(kind, *(Inches(v) for v in (x, y, w, h)))
    paint(shape, color)
    return shape


def label(container, text, size, color, font, bold=False, center=False):
    frame = container.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = Inches(.07)
    frame.margin_top = frame.margin_bottom = Inches(.02)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    for index, line in enumerate(text.splitlines()):
        p = frame.add_paragraph() if index else frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
        p.space_after = Pt(0)
        r = p.add_run()
        r.text = line
        r.font.name, r.font.size, r.font.bold = font, Pt(size), bold
        r.font.color.rgb = rgb(color)
        ea = OxmlElement("a:ea")
        ea.set("typeface", font)
        r._r.get_or_add_rPr().append(ea)


def text(slide, x, y, w, h, words, size, color, font, bold=False, center=False):
    shape = slide.shapes.add_textbox(*(Inches(v) for v in (x, y, w, h)))
    label(shape, words, size, color, font, bold, center)


def panel(slide, x, y, w, h, words, fill, color, font, size):
    shape = rect(slide, x, y, w, h, fill)
    label(shape, words, size, color, font, bold=True, center=True)


def page(prs, font, title, claim, conclusion, time, notes):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, .29, .10, 12.7, .56, title, 29, NAVY, font, True)
    rect(s, .34, .77, 12.65, .035, NAVY)
    rect(s, .34, .93, .09, .34, TEAL)
    text(s, .51, .85, 12.40, .5, claim, 17, INK, font, True)
    rect(s, .34, 6.79, 12.65, .42, NAVY)
    text(s, .46, 6.79, 12.38, .42, conclusion, 13, WHITE, font, True)
    s.notes_slide.notes_text_frame.text = f"建议用时 {time} 秒\n\n{notes}"
    return s


def sample_deck(font):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13 + 1 / 3), Inches(7.5)
    s = page(prs, font, "1　一次测量为什么分不开两种热阻？",
             "热量依次穿过上界面、试样和下界面，两端温差包含三段贡献。",
             "可检验的问题　改变厚度时，随厚度增长的部分与保持不变的部分能否分开？", 45,
             "先指向热流方向。两个接触界面和试样串联，共享相同的面热流密度。公式采用一维稳态近似。图为方法示意。")
    text(s, .40, 1.49, 5.6, .43, "稳态测量剖面（方法示意）", 18, BLUE, font, True)
    layers = [("热端板", .53, BLUE), ("上接触界面", .36, RUST), ("待测试样　厚度 L", 1.04, TEAL),
              ("下接触界面", .36, RUST), ("冷端板", .53, BLUE)]
    y = 2.12
    for caption, height, color in layers:
        panel(s, .66, y, 4.18, height, caption, color, WHITE, font, 14)
        y += height
    rect(s, 5.00, 2.17, .52, 2.68, NAVY, MSO_SHAPE.DOWN_ARROW)
    text(s, .66, 5.28, 5.0, .88, "温差 ΔT 取自两端板。\n箭头表示面热流密度 q 的方向。", 14, GRAY, font)
    text(s, 6.05, 1.49, 6.6, .44, "可观测量与待估参数", 19, NAVY, font, True)
    for i, (name, desc) in enumerate([
            ("测量", "两端温差 ΔT（K）和面热流密度 q（W/m²）"),
            ("模型", "面积热阻 Rₐ = ΔT/q = L/k + R꜀"),
            ("分解", "k 为材料热导率；R꜀ 为两侧接触面积热阻之和。")]):
        yy = 2.13 + .99 * i
        panel(s, 6.05, yy, .92, .58, name, LIGHT, BLUE, font, 14)
        text(s, 7.07, yy - .05, 5.65, .74, desc, 14, INK, font)
    rect(s, 6.05, 5.32, 6.65, .84, MINT)
    text(s, 6.15, 5.37, 6.45, .72, "假设　一维稳态传热，同一界面条件下接触热阻在厚度扫描中保持稳定。", 14, TEAL, font, True)

    # R in units of 10^-3 m² K/W, L in mm; numerical slope is 1/k.
    thickness = [0.5, 1.0, 2.0, 3.5]
    conductivity = 4.0
    contacts = [("界面 A", .10, TEAL), ("界面 B", .22, RUST)]
    s = page(prs, font, "2　厚度扫描把斜率与截距分开",
             "在同一材料上改变接触条件，模型预期两线斜率相同，截距随界面改变。",
             "读图判断　斜率对应材料热导率的倒数，向零厚度外推的截距对应总接触面积热阻。", 50,
             "四个横坐标不等距，使用原生 XY 散点图。构造数据无噪声，用于解释预期关系。截距由模型外推，未把零厚度画成观测点。")
    data = XyChartData()
    for name, intercept, _ in contacts:
        series = data.add_series(name)
        for length in thickness:
            series.add_data_point(length, length / conductivity + intercept)
    plot = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(.32), Inches(1.65),
                              Inches(7.42), Inches(4.76), data).chart
    plot.has_legend = True
    plot.legend.position = XL_LEGEND_POSITION.BOTTOM
    plot.legend.include_in_layout = False
    for axis, title in [(plot.category_axis, "厚度 L（mm）"), (plot.value_axis, "面积热阻（10⁻³ m²·K/W）")]:
        axis.has_title = True
        axis.axis_title.text_frame.text = title
        axis.minimum_scale = 0
        axis.tick_labels.font.size = Pt(11)
    for series, (_, _, color) in zip(plot.series, contacts):
        series.marker.style = XL_MARKER_STYLE.CIRCLE
        series.marker.size = 6
        series.format.line.color.rgb = rgb(color)
        series.marker.format.fill.solid()
        series.marker.format.fill.fore_color.rgb = rgb(color)
    text(s, 7.95, 1.65, 4.92, .52, "读一个点，核对一条线", 19, NAVY, font, True)
    text(s, 7.95, 2.30, 4.85, 1.10, "当 L = 2 mm，材料项为 0.50。\n加界面 A 的 0.10，总值为 0.60。", 15, INK, font)
    text(s, 7.95, 3.49, 4.80, .90, "改用界面 B，总值为 0.72。两线竖向间距为 0.12。", 15, INK, font)
    rect(s, 7.94, 4.77, 4.91, 1.24, PINK)
    text(s, 8.05, 4.80, 4.68, 1.16, "构造数据　k = 4 W/(m·K)。热阻数值单位同纵轴。曲线仅说明模型预期。", 14, RUST, font)

    s = page(prs, font, "3　真实试验如何验证这项分解？",
             "先检查热流稳定和跨厚度残差，再判断斜率差异能否归因于材料。",
             "拟交付　带测量不确定度的原始记录、逐次拟合、残差图、适用厚度区间和偏离原因。", 40,
             "这是拟议验证方案。公开构造数据没有独立重复，无法估计实际精度。验收阈值应来自设备能力、协议或预实验。")
    rows = [
        ["待检验假设", "实验对照或记录", "判读与后续动作"],
        ["达到一维稳态", "核对两端传感器漂移、稳态热流与侧向损失。", "稳态条件不满足时，检查隔热与采样时段。"],
        ["接触项可重复", "同一接触条件下独立拆装复测，记录压力和表面状态。", "比较截距及其不确定度，分离装夹造成的波动。"],
        ["材料项跨厚度一致", "分别拟合各组，绘制残差随厚度变化，比较斜率。", "若残差有系统结构，检查侧向传热或界面条件变化。"]]
    frame = s.shapes.add_table(4, 3, Inches(.36), Inches(1.72), Inches(12.56), Inches(3.95))
    table = frame.table
    for col, width in zip(table.columns, [2.61, 4.89, 5.06]):
        col.width = Inches(width)
    for i, row in enumerate(rows):
        for j, words in enumerate(row):
            cell = table.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(NAVY if i == 0 else LIGHT if j == 0 else WHITE)
            label(cell, words, 14 if i else 15, WHITE if i == 0 else INK, font, not i or not j)
    text(s, .45, 5.93, 12.32, .60, "边界　示例展示验证逻辑。正式汇报中应填入真实的试验批次、重复次数、验收条件与出处。", 14, GRAY, font)
    return prs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new .pptx path")
    parser.add_argument("--font", default="Microsoft YaHei", help="installed CJK font family")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".pptx":
        parser.error("output must end in .pptx")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    from io import BytesIO
    data = BytesIO()
    sample_deck(args.font).save(data)
    with args.output.open("xb") as output:
        output.write(data.getvalue())
    print(args.output)


if __name__ == "__main__":
    main()
