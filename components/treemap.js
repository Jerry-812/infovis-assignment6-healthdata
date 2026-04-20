import { format, hierarchy, scaleOrdinal, schemeDark2, treemap } from "d3";

export function TreeMap(props) {
    const { margin, svg_width, svg_height, tree, selectedCell, setSelectedCell } = props;
    const innerWidth = svg_width - margin.left - margin.right;
    const innerHeight = svg_height - margin.top - margin.bottom;

    if (!tree?.children || tree.children.length === 0) {
        return (
            <svg
                viewBox={`0 0 ${svg_width} ${svg_height}`}
                preserveAspectRatio="xMidYMid meet"
                style={{ width: "100%", height: "100%" }}
            >
                <g transform={`translate(${margin.left}, ${margin.top})`}>
                    <text x={0} y={18} fontSize={14} fill="#555">
                        Please select at least one attribute.
                    </text>
                </g>
            </svg>
        );
    }

    const attrOrder = {
        heart_disease: ["0", "1"],
        stroke: ["0", "1"],
        gender: ["Female", "Male", "Other"],
        ever_married: ["No", "Yes"],
        hypertension: ["0", "1"]
    };

    const orderedHierarchy = hierarchy(tree)
        .sum((d) => (d.children ? 0 : d.value || 0))
        .sort((a, b) => {
            if (a.data.attr && a.data.attr === b.data.attr && attrOrder[a.data.attr]) {
                const order = attrOrder[a.data.attr];
                const ai = order.indexOf(a.data.name);
                const bi = order.indexOf(b.data.name);
                if (ai !== -1 || bi !== -1) {
                    return (ai === -1 ? Number.POSITIVE_INFINITY : ai) - (bi === -1 ? Number.POSITIVE_INFINITY : bi);
                }
            }
            return b.value - a.value;
        });

    const leavesPreview = orderedHierarchy.leaves();
    const parentCategoriesPreview = Array.from(new Set(leavesPreview.map((d) => d.parent?.data?.name).filter(Boolean)));
    const legendHeight = parentCategoriesPreview.length > 0 ? 32 : 0;
    const chartHeight = Math.max(0, innerHeight - legendHeight);

    const treemapLayout = treemap()
        .size([innerWidth, chartHeight])
        .padding(2)
        .round(true);

    const root = treemapLayout(orderedHierarchy);

    const leaves = root.leaves();
    const topLevelNodes = root.children || [];
    const parentCategories = parentCategoriesPreview;
    const preferredOrder = ["Female", "Male", "Other"];
    const parentDomain = [
        ...preferredOrder.filter((name) => parentCategories.includes(name)),
        ...parentCategories.filter((name) => !preferredOrder.includes(name)).sort()
    ];
    const colorMap = scaleOrdinal().domain(parentDomain).range(schemeDark2);

    const getPathToRoot = (node) =>
        node
            .ancestors()
            .slice(0, -1)
            .reverse()
            .map((ancestor) => ({ name: ancestor.data.name, attr: ancestor.data.attr }));

    const samePath = (a, b) =>
        Array.isArray(a) &&
        Array.isArray(b) &&
        a.length === b.length &&
        a.every((item, i) => item.name === b[i].name && item.attr === b[i].attr);

    const legendAttr = leaves[0]?.parent?.data?.attr || "";

    return (
        <svg
            viewBox={`0 0 ${svg_width} ${svg_height}`}
            preserveAspectRatio="xMidYMid meet"
            style={{ width: "100%", height: "100%" }}
        >
            <g transform={`translate(${margin.left}, ${margin.top})`}>
                <g transform={`translate(0, ${legendHeight})`}>
                    {leaves.map((d, i) => {
                        const x = d.x0;
                        const y = d.y0;
                        const width = d.x1 - d.x0;
                        const height = d.y1 - d.y0;
                        const path = getPathToRoot(d);
                        const parentName = d.parent?.data?.name;
                        const highlighted = samePath(path, selectedCell);

                        return (
                            <g
                                key={`leaf-${i}-${d.data.attr}-${d.data.name}`}
                                transform={`translate(${x}, ${y})`}
                                onMouseOver={() => setSelectedCell(path)}
                                onMouseOut={() => setSelectedCell(null)}
                            >
                                <rect
                                    width={width}
                                    height={height}
                                    fill={highlighted ? "#d7301f" : colorMap(parentName)}
                                    stroke="#ffffff"
                                    strokeWidth={1}
                                    opacity={0.8}
                                />
                                <TextLabel node={d} width={width} height={height} />
                            </g>
                        );
                    })}

                    {topLevelNodes.map((d, i) => {
                        const width = d.x1 - d.x0;
                        const height = d.y1 - d.y0;
                        const rotate = width < height;
                        const topLabel = `${d.data.attr}: ${d.data.name}`;
                        const fitFactor = 0.62;
                        const fontSize = rotate
                            ? Math.max(18, Math.min(height / (topLabel.length * fitFactor), width * 0.62))
                            : Math.max(18, Math.min(width / (topLabel.length * fitFactor), height * 0.62));
                        const overlayTextColor = "#2f4f4f";
                        const overlayTextOpacity = 0.42;

                        return (
                            <g key={`group-${i}`} transform={`translate(${d.x0}, ${d.y0})`}>
                                <rect width={width} height={height} fill="none" stroke="#2c2c2c" strokeWidth={1.5} />
                                <text
                                    x={width / 2}
                                    y={height / 2}
                                    textAnchor="middle"
                                    dominantBaseline="middle"
                                    fill={overlayTextColor}
                                    opacity={overlayTextOpacity}
                                    fontSize={fontSize}
                                    fontWeight={700}
                                    transform={rotate ? `rotate(90, ${width / 2}, ${height / 2})` : undefined}
                                    pointerEvents="none"
                                >
                                    {topLabel}
                                </text>
                            </g>
                        );
                    })}
                </g>

                <g transform="translate(0, 0)">
                    {parentDomain.map((name, i) => (
                        <g key={`legend-${name}`} transform={`translate(${i * 190}, 0)`}>
                            <rect width={20} height={20} fill={colorMap(name)} />
                            <text x={30} y={16} fontSize={12} fill="#222">
                                {`${legendAttr}: ${name}`}
                            </text>
                        </g>
                    ))}
                </g>
            </g>
        </svg>
    );
}

function TextLabel({ node, width, height }) {
    if (width < 10 || height < 10) {
        return null;
    }

    const formatPercent = format(".1%");
    const portion = Number.isFinite(node?.data?.portion)
        ? node.data.portion
        : node.parent && node.parent.value
            ? node.value / node.parent.value
            : null;

    const lines = [`${node.data.attr}:${node.data.name}`];
    if (portion !== null) {
        lines.push(`Value: ${formatPercent(portion)}`);
    } else {
        lines.push(`Value: ${node.value}`);
    }

    return (
        <foreignObject width={width} height={height}>
            <div
                xmlns="http://www.w3.org/1999/xhtml"
                style={{
                    fontSize: "0.6em",
                    fontWeight: 600,
                    padding: "2px",
                    color: "#f8f8f8",
                    lineHeight: 1.2,
                    overflow: "hidden",
                    pointerEvents: "none"
                }}
            >
                {lines.map((line, i) => (
                    <div key={`line-${i}`}>{line}</div>
                ))}
            </div>
        </foreignObject>
    );
}

  
