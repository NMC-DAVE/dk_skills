"""Build three editable scientific slide layouts around one synthetic heat-flow example."""
import argparse
import re
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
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
        for token in re.split(r"(【[^】]+】)", line):
            if not token:
                continue
            emphasis = token.startswith("【") and token.endswith("】")
            r = p.add_run()
            r.text = token[1:-1] if emphasis else token
            r.font.name, r.font.size, r.font.bold = font, Pt(size), bold or emphasis
            r.font.color.rgb = rgb(RUST if emphasis else color)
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


def mini_plot(slide, x, y, w, h, traces, minimum=0, maximum=None):
    """Native XY panels for the distribution of temperature and diagnostic signatures."""
    data = XyChartData()
    for name, points, _ in traces:
        series = data.add_series(name)
        for a, b in points:
            series.add_data_point(a, b)
    plot = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES,
                                  *(Inches(v) for v in (x, y, w, h)), data).chart
    plot.has_legend = False
    plot.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    plot.value_axis.minimum_scale = minimum
    if maximum is not None:
        plot.value_axis.maximum_scale = maximum
        if minimum < 0:
            plot.value_axis.major_unit = (maximum - minimum) / 4
    for axis in (plot.category_axis, plot.value_axis):
        axis.tick_labels.font.size = Pt(10)
    for series, (_, _, color) in zip(plot.series, traces):
        series.format.line.color.rgb = rgb(color)
        series.format.line.width = Pt(2.3)
        series.marker.style = XL_MARKER_STYLE.CIRCLE
        series.marker.size = 4
        series.marker.format.fill.solid()
        series.marker.format.fill.fore_color.rgb = rgb(color)
    return plot


def evidence_table(slide, x, y, widths, heights, rows, font, size=12):
    frame = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y),
                                   Inches(sum(widths)), Inches(sum(heights)))
    table = frame.table
    for col, width in zip(table.columns, widths):
        col.width = Inches(width)
    for i, row in enumerate(rows):
        table.rows[i].height = Inches(heights[i])
        for j, words in enumerate(row):
            cell = table.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(NAVY if i == 0 else LIGHT if j == 0 else WHITE)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            label(cell, words, size, WHITE if i == 0 else INK, font, i == 0 or j == 0)
    return table


def sample_deck(font):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13 + 1 / 3), Inches(7.5)
    s = page(prs, font, "1　一次测量为什么分不开两种热阻？",
             "热量依次穿过上界面、试样和下界面，两端温差包含【三段贡献】。",
             "可检验的问题　改变厚度时，随厚度增长的部分与保持不变的部分能否分开？", 45,
             "先指向热流方向。再读相邻温度剖面中的两次跳变和中间斜段。两个接触界面和试样串联，共享相同的面热流密度。公式采用一维稳态近似。图为方法示意。")
    text(s, .41, 1.47, 4.12, .4, "测量对象　板—界面—试样", 16, BLUE, font, True)
    layers = [("热端板　300.60 K", .50, BLUE), ("上接触界面", .38, RUST),
              ("试样　L = 2 mm", .90, TEAL), ("下接触界面", .38, RUST),
              ("冷端板　300.00 K", .50, BLUE)]
    y = 2.05
    for caption, height, color in layers:
        panel(s, .45, y, 3.18, height, caption, color, WHITE, font, 13)
        y += height
    rect(s, 3.75, 2.12, .39, 2.44, NAVY, MSO_SHAPE.DOWN_ARROW)
    text(s, .42, 4.86, 3.95, .64, "同一面热流密度 q = 1,000 W/m²，传感器读取两端板之间的温差。", 13, INK, font)
    panel(s, .44, 5.68, 3.75, .61, "实测通道　ΔT 与 q", LIGHT, BLUE, font, 14)

    text(s, 4.38, 1.47, 4.72, .42, "局部读数　温度降落在哪里？", 16, BLUE, font, True)
    text(s, 4.46, 1.98, 4.29, .34, "纵轴　相对冷端温升（K）", 12, GRAY, font)
    mini_plot(s, 4.40, 2.35, 4.53, 2.38,
              [("温度剖面", [(0,.60),(0,.55),(2,.05),(2,0)], TEAL)], maximum=.65)
    text(s, 4.64, 4.65, 4.17, .33, "横轴　沿热流的距离（mm）", 12, GRAY, font, center=True)
    text(s, 4.42, 5.10, 4.46, .51, "界面处各跳变【0.05 K】，试样内部线性下降【0.50 K】。", 13, INK, font)
    panel(s, 4.42, 5.68, 4.48, .61, "两端温差　0.05 + 0.50 + 0.05 = 0.60 K", MINT, TEAL, font, 13)

    rect(s, 9.12, 1.64, .025, 4.75, LIGHT)
    text(s, 9.29, 1.47, 3.63, .42, "从读数到待估量", 16, BLUE, font, True)
    for i, (name, desc) in enumerate([
            ("观测", "面积热阻 Rₐ = ΔT/q"),
            ("模型", "Rₐ = L/k + R꜀"),
            ("分解", "k 为热导率，R꜀ 为两侧接触面积热阻之和。")]):
        yy = 2.03 + .85*i
        panel(s, 9.28, yy, .75, .45, name, LIGHT, BLUE, font, 12)
        text(s, 10.09, yy-.03, 2.78, .65, desc, 13, INK, font)
    text(s, 9.28, 4.74, 3.57, 1.55, "构造示例采用一维稳态模型，两侧界面均分接触热阻。单次测量只给总量；改变【厚度】才能检验分解。", 14, INK, font)

    # R in units of 10^-3 m² K/W, L in mm; numerical slope is 1/k.
    thickness = [0.5, 1.0, 2.0, 3.5]
    conductivity = 4.0
    contacts = [("界面 A", .10, TEAL), ("界面 B", .22, RUST)]
    s = page(prs, font, "2　厚度扫描把斜率与截距分开",
             "在同一材料上改变接触条件，模型预期【斜率相同】，而【截距随界面改变】。",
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
    text(s, 7.91, 1.45, 4.95, .44, "用原始数表核对曲线", 17, NAVY, font, True)
    values = [["L / mm", "材料项", "界面 A 总量", "界面 B 总量"]]
    for length in thickness:
        part = length / conductivity
        values.append([f"{length:g}", f"{part:.3f}", f"{part+contacts[0][1]:.3f}", f"{part+contacts[1][1]:.3f}"])
    evidence_table(s, 7.97, 2.05, [1.02,1.09,1.36,1.36],[.43]*5,values,font,11)
    text(s, 7.97, 4.25, 4.83, .45, "构造数据。表中热阻单位均为 10⁻³ m²·K/W。", 12, GRAY, font)
    rect(s, 7.97, 4.86, 4.83, 1.35, MINT)
    text(s, 8.06, 4.89, 4.62, 1.25, "L = 2 mm：0.720 − 0.600 = 【0.120】\n四组差值一致。斜率均为 0.250，对应 k = 4 W/(m·K)。", 14, INK, font)

    s = page(prs, font, "3　真实试验如何验证这项分解？",
             "先检查【热流稳定】和【跨厚度残差】，再判断斜率差异能否归因于材料。",
             "拟交付　带测量不确定度的原始记录、逐次拟合、残差图、适用厚度区间和偏离原因。", 40,
             "两幅小图分别说明趋稳与残差诊断，均为独立构造的示意，请勿当作第二页数据的残差。这是拟议验证方案。公开构造数据没有独立重复，无法估计实际精度。验收阈值应来自设备能力、协议或预实验。")
    rows = [
        ["待检验假设", "实验对照或记录", "判读与后续动作"],
        ["达到一维稳态", "核对两端传感器漂移、稳态热流与侧向损失。", "稳态条件不满足时，检查隔热与采样时段。"],
        ["接触项可重复", "同一接触条件下独立拆装复测，记录压力和表面状态。", "比较截距及其不确定度，分离装夹造成的波动。"],
        ["材料项跨厚度一致", "分别拟合各组，绘制残差随厚度变化，比较斜率。", "若残差有系统结构，检查侧向传热或界面条件变化。"]]
    text(s,.42,1.45,4.21,.38,"①　稳态检查",16,BLUE,font,True)
    text(s,4.72,1.45,4.12,.38,"②　拟合后查结构性残差",16,TEAL,font,True)
    text(s,9.09,1.45,3.85,.38,"③　独立拆装复测",16,RUST,font,True)
    mini_plot(s,.39,1.91,4.04,1.55,[("温差",[(0,.2),(1,.44),(2,.55),(3,.59),(4,.60),(5,.60)],BLUE)],maximum=.66)
    mini_plot(s,4.69,1.91,4.13,1.55,[("构造残差",[(.5,.04),(1,-.018),(2,-.05),(3.5,.028)],TEAL)],minimum=-.06,maximum=.06)
    text(s,.43,3.46,4.11,.59,"横轴为时间步，纵轴为温差（K）。构造曲线演示趋稳的读法。",11,GRAY,font)
    text(s,4.73,3.46,4.10,.59,"横轴为厚度（mm），纵轴为残差（纵轴单位同第 2 页）。此图为独立构造的偏离情形。",11,GRAY,font)
    for idx,name in enumerate(["拆装","复测","比较截距"]):
        panel(s,9.13+idx*1.26,2.11,1.12,.45,name,[LIGHT,MINT,PINK][idx],[BLUE,TEAL,RUST][idx],font,12)
    text(s,9.14,2.76,3.67,1.12,"固定压力与表面处理，比较每次拆装的截距及不确定度。真实批次与测量误差由实验记录给出。",13,INK,font)
    evidence_table(s,.37,4.20,[2.48,4.62,5.45],[.39,.55,.55,.62],rows,font,12)
    text(s,.44,6.39,12.35,.28,"验证设计示意。稳态阈值、重复次数与可接受误差，应由设备能力和实验协议确定。",11,GRAY,font)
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
