import random
import math
import flet as ft


def distance(a, b):
    d = 0
    for i in range(len(a)):
        d += (a[i] - b[i]) ** 2
    return math.sqrt(d)


def mean(points):
    m = []
    for i in range(len(points[0])):
        s = 0
        for p in points:
            s += p[i]
        m.append(s / len(points))
    return m


def kmeans(X, k, max_iter=100, initial_centroids=None):
    random.seed(1)

    if initial_centroids is not None and len(initial_centroids) == k:
        centroids = [c[:] for c in initial_centroids]
    else:
        centroids = random.sample(X, k)

    for _ in range(max_iter):
        clusters = [[] for _ in range(k)]
        for x in X:
            d_min = float("inf")
            idx = 0
            for i in range(k):
                d = distance(x, centroids[i])
                if d < d_min:
                    d_min = d
                    idx = i
            clusters[idx].append(x)

        new_centroids = []
        for i in range(k):
            if clusters[i]:
                new_centroids.append(mean(clusters[i]))
            else:
                new_centroids.append(centroids[i])

        if new_centroids == centroids:
            break

        centroids = new_centroids

    labels = []
    for x in X:
        d_min = float("inf")
        idx = 0
        for i in range(k):
            d = distance(x, centroids[i])
            if d < d_min:
                d_min = d
                idx = i
        labels.append(idx)

    return labels, centroids


def main(page: ft.Page):
    page.title = "K-means Dashboard"
    page.padding = 10
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#101018"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.AUTO

    card_bg = "#181825"
    accent = "#8e44ff"
    accent_soft = "#2c2b40"
    danger = "#e53935"

    cluster_colors = [
        "#ff6b6b",
        "#4ecdc4",
        "#feca57",
        "#54a0ff",
        "#ff9ff3",
        "#1dd1a1",
        "#ee5253",
        "#5f27cd",
    ]

    sub_header = ft.Text(
        "Paste your points, set k, optionally add starting centroids, or generate random data.",
        size=12,
    )

    points_input = ft.TextField(
        label="Data points (one per line, values separated by space or comma)",
        multiline=True,
        min_lines=6,
        max_lines=10,
        width=430,
        border_radius=8,
        border_color="#555",
        bgcolor="#11111a",
    )

    centroids_input = ft.TextField(
        label="Initial centroids (optional, same format, one per line)",
        multiline=True,
        min_lines=3,
        max_lines=8,
        width=430,
        border_radius=8,
        border_color="#555",
        bgcolor="#11111a",
    )

    k_input = ft.TextField(
        label="Number of clusters k",
        value="2",
        width=120,
        border_radius=8,
        border_color="#555",
        bgcolor="#11111a",
    )

    n_points_input = ft.TextField(
        label="Number of points",
        value="30",
        width=80,
        border_radius=8,
        border_color="#555",
        bgcolor="#11111a",
    )
    dim_input = ft.TextField(
        label="Dimensions",
        value="2",
        width=80,
        border_radius=8,
        border_color="#555",
        bgcolor="#11111a",
    )
    min_input = ft.TextField(
        label="Min value",
        value="0",
        width=80,
        border_radius=8,
        border_color="#555",
        bgcolor="#11111a",
    )
    max_input = ft.TextField(
        label="Max value",
        value="10",
        width=80,
        border_radius=8,
        border_color="#555",
        bgcolor="#11111a",
    )

    status_text = ft.Text(color="#ff7675", size=12)
    centroids_text = ft.Text("Centroids will appear here.", size=12)
    cluster_summary = ft.Text("No clustering yet.", size=12)

    data_table = ft.DataTable(
        columns=[ft.DataColumn(ft.Text("No data"))],
        rows=[],
        data_row_color={"hovered": "#222237"},
        heading_row_color="#202030",
        column_spacing=20,
    )

    def clear_table_placeholder():
        data_table.columns = [ft.DataColumn(ft.Text("No data"))]
        data_table.rows = []

    scatter_container = ft.Container(
        height=220,
        bgcolor="#11111a",
        border_radius=12,
        padding=8,
        content=ft.Text(
            "2D scatter plot will appear here (only for 2D data).",
            size=12,
            color="#bbbbbb",
        ),
    )

    bar_chart_container = ft.Container(
        height=120,
        bgcolor="#11111a",
        border_radius=12,
        padding=8,
        content=ft.Text(
            "Cluster size chart will appear here.",
            size=12,
            color="#bbbbbb",
        ),
    )

    def parse_nd_block(text: str, expected_dim=None):
        X = []
        dim = expected_dim

        for line_no, line in enumerate(text.splitlines(), start=1):
            line = line.strip()
            if not line:
                continue

            line = line.replace(",", " ")
            parts = [p for p in line.split() if p]

            if dim is None:
                dim = len(parts)
                if dim == 0:
                    continue
            else:
                if len(parts) != dim:
                    raise ValueError(
                        f"Line {line_no}: expected {dim} values, got {len(parts)}"
                    )

            try:
                nums = [float(p) for p in parts]
            except ValueError:
                raise ValueError(f"Line {line_no}: could not parse all numbers")

            X.append(nums)

        if not X:
            raise ValueError("No valid lines found.")

        return X, dim

    def build_cluster_bar_chart(counts):
        if not counts:
            return ft.Text("No clusters yet.", size=12, color="#bbbbbb")

        max_count = max(counts) if max(counts) > 0 else 1
        bars = []
        for i, c in enumerate(counts):
            height = 20 + 70 * (c / max_count)
            bars.append(
                ft.Column(
                    spacing=4,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(str(c), size=10),
                        ft.Container(
                            width=22,
                            height=height,
                            bgcolor=cluster_colors[i % len(cluster_colors)],
                            border_radius=6,
                        ),
                        ft.Text(f"C{i}", size=10),
                    ],
                )
            )
        return ft.Row(
            controls=bars,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12,
        )

    def build_scatter_2d(points, labels, centroids):
        if not points:
            return ft.Text("No points yet.", size=12, color="#bbbbbb")

        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)

        if x_min == x_max:
            x_min -= 1
            x_max += 1
        if y_min == y_max:
            y_min -= 1
            y_max += 1

        width = 320
        height = 200
        margin = 12

        def sx(x):
            return margin + (x - x_min) / (x_max - x_min) * (width - 2 * margin)

        def sy(y):
            return margin + (y_max - y) / (y_max - y_min) * (height - 2 * margin)

        controls = []

        for (x, y), label in zip(points, labels):
            controls.append(
                ft.Container(
                    left=sx(x),
                    top=sy(y),
                    width=8,
                    height=8,
                    border_radius=4,
                    bgcolor=cluster_colors[label % len(cluster_colors)],
                )
            )

        for i, c in enumerate(centroids):
            x, y = c[0], c[1]
            controls.append(
                ft.Container(
                    left=sx(x) - 6,
                    top=sy(y) - 6,
                    width=14,
                    height=14,
                    border_radius=7,
                    bgcolor="#ffffff",
                    border=ft.border.all(2, cluster_colors[i % len(cluster_colors)]),
                )
            )

        return ft.Stack(
            controls=controls,
            width=width,
            height=height,
        )

    def generate_random_points(e):
        status_text.value = ""
        centroids_text.value = "Centroids will appear here."
        clear_table_placeholder()
        scatter_container.content = ft.Text(
            "2D scatter plot will appear here (only for 2D data).",
            size=12,
            color="#bbbbbb",
        )
        bar_chart_container.content = ft.Text(
            "Cluster size chart will appear here.",
            size=12,
            color="#bbbbbb",
        )

        try:
            n = int(n_points_input.value)
            if n <= 0:
                raise ValueError("Number of points must be > 0")

            dim = int(dim_input.value)
            if dim <= 0:
                raise ValueError("Dimensions must be > 0")

            vmin = float(min_input.value)
            vmax = float(max_input.value)
            if vmin >= vmax:
                raise ValueError("Min must be < Max")
        except ValueError as err:
            status_text.value = f"Random data error: {err}"
            page.update()
            return

        lines = []
        for _ in range(n):
            nums = [random.uniform(vmin, vmax) for _ in range(dim)]
            lines.append(",".join(f"{x:.3f}" for x in nums))

        points_input.value = "\n".join(lines)
        centroids_input.value = ""
        cluster_summary.value = f"Generated {n} points in {dim}D."
        page.update()

    def run_kmeans_cb(e):
        status_text.value = ""
        centroids_text.value = ""
        clear_table_placeholder()
        cluster_summary.value = ""
        scatter_container.content = ft.Text(
            "2D scatter plot will appear here (only for 2D data).",
            size=12,
            color="#bbbbbb",
        )
        bar_chart_container.content = ft.Text(
            "Cluster size chart will appear here.",
            size=12,
            color="#bbbbbb",
        )

        try:
            X, dim = parse_nd_block(points_input.value)
        except ValueError as err:
            status_text.value = f"Points error: {err}"
            page.update()
            return

        try:
            k = int(k_input.value)
            if k < 1 or k > len(X):
                raise ValueError()
        except ValueError:
            status_text.value = f"k must be an integer between 1 and {len(X)}."
            page.update()
            return

        initial_centroids = None
        if centroids_input.value.strip():
            try:
                C, cdim = parse_nd_block(centroids_input.value, expected_dim=dim)
            except ValueError as err:
                status_text.value = f"Centroids error: {err}"
                page.update()
                return

            if len(C) != k:
                status_text.value = f"You gave {len(C)} centroids but k = {k}."
                page.update()
                return

            initial_centroids = C

        labels, centroids = kmeans(X, k, initial_centroids=initial_centroids)

        lines = []
        for i, c in enumerate(centroids):
            coords = ", ".join(f"{v:.4f}" for v in c)
            lines.append(f"Cluster {i}: [{coords}]")
        centroids_text.value = "Centroids:\n" + "\n".join(lines)

        counts = [labels.count(i) for i in range(k)]
        summary_parts = [f"C{i}: {counts[i]} points" for i in range(k)]
        cluster_summary.value = "Cluster sizes: " + " | ".join(summary_parts)

        columns = [ft.DataColumn(ft.Text("Index"))]
        for d in range(dim):
            columns.append(ft.DataColumn(ft.Text(f"Dim {d+1}")))
        columns.append(ft.DataColumn(ft.Text("Cluster")))
        data_table.columns = columns

        rows = []
        for idx, point in enumerate(X):
            cells = [ft.DataCell(ft.Text(str(idx)))]
            for v in point:
                cells.append(ft.DataCell(ft.Text(f"{v:.3f}")))
            cells.append(ft.DataCell(ft.Text(str(labels[idx]))))
            rows.append(ft.DataRow(cells=cells))
        data_table.rows = rows

        bar_chart_container.content = build_cluster_bar_chart(counts)

        if dim == 2:
            scatter_container.content = build_scatter_2d(X, labels, centroids)
        else:
            scatter_container.content = ft.Text(
                "Scatter plot is only shown for 2D data.",
                size=12,
                color="#bbbbbb",
            )

        page.update()

    def reset_all(e):
        points_input.value = ""
        centroids_input.value = ""
        k_input.value = "2"
        n_points_input.value = "30"
        dim_input.value = "2"
        min_input.value = "0"
        max_input.value = "10"
        status_text.value = ""
        centroids_text.value = "Centroids will appear here."
        cluster_summary.value = "No clustering yet."
        clear_table_placeholder()
        scatter_container.content = ft.Text(
            "2D scatter plot will appear here (only for 2D data).",
            size=12,
            color="#bbbbbb",
        )
        bar_chart_container.content = ft.Text(
            "Cluster size chart will appear here.",
            size=12,
            color="#bbbbbb",
        )
        page.update()

    run_button = ft.ElevatedButton(
        "Run K-means",
        on_click=run_kmeans_cb,
        style=ft.ButtonStyle(
            bgcolor=accent,
            color="#ffffff",
            shape=ft.RoundedRectangleBorder(radius=12),
        ),
    )
    reset_button = ft.ElevatedButton(
        "Reset",
        on_click=reset_all,
        style=ft.ButtonStyle(
            bgcolor=danger,
            color="#ffffff",
            shape=ft.RoundedRectangleBorder(radius=12),
        ),
    )
    random_button = ft.ElevatedButton(
        "Generate random points",
        on_click=generate_random_points,
        style=ft.ButtonStyle(
            bgcolor=accent,
            color="#ffffff",
            shape=ft.RoundedRectangleBorder(radius=8),
        ),
    )

    left_card = ft.Container(
        bgcolor=card_bg,
        border_radius=16,
        padding=15,
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Text("Data & Parameters", size=16, weight=ft.FontWeight.BOLD),
                points_input,
                centroids_input,
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Container(
                            bgcolor=accent_soft,
                            border_radius=12,
                            padding=10,
                            content=ft.Column(
                                spacing=6,
                                controls=[
                                    ft.Text("Clusters (k)", size=12, color="#bbbbff"),
                                    k_input,
                                ],
                            ),
                        ),
                        ft.Container(
                            bgcolor=accent_soft,
                            border_radius=12,
                            padding=10,
                            content=ft.Column(
                                spacing=4,
                                controls=[
                                    ft.Text("Random generator", size=12, color="#bbbbff"),
                                    ft.Row(
                                        spacing=6,
                                        controls=[n_points_input, dim_input],
                                    ),
                                    ft.Row(
                                        spacing=6,
                                        controls=[min_input, max_input],
                                    ),
                                    random_button,
                                ],
                            ),
                        ),
                    ],
                ),
                ft.Row(
                    spacing=10,
                    controls=[run_button, reset_button],
                ),
                status_text,
            ],
        ),
    )

    stats_card = ft.Container(
        bgcolor=card_bg,
        border_radius=16,
        padding=15,
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text("Summary", size=16, weight=ft.FontWeight.BOLD),
                ft.Text("Cluster overview", size=12, color="#bbbbbb"),
                ft.Container(
                    bgcolor="#11111a",
                    border_radius=12,
                    padding=10,
                    content=cluster_summary,
                ),
                ft.Text("Centroids", size=12, color="#bbbbbb"),
                ft.Container(
                    bgcolor="#11111a",
                    border_radius=12,
                    padding=10,
                    content=centroids_text,
                ),
            ],
        ),
    )

    diagrams_card = ft.Container(
        bgcolor=card_bg,
        border_radius=16,
        padding=15,
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text("Diagrams", size=16, weight=ft.FontWeight.BOLD),
                ft.Text("2D scatter (points and centroids)", size=12, color="#bbbbbb"),
                scatter_container,
                ft.Text("Cluster sizes", size=12, color="#bbbbbb"),
                bar_chart_container,
            ],
        ),
    )

    right_column = ft.Column(
        spacing=10,
        controls=[stats_card, diagrams_card],
        expand=True,
    )

    table_card = ft.Container(
        bgcolor=card_bg,
        border_radius=16,
        padding=15,
        margin=ft.margin.only(top=10),
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text("Points and cluster labels", size=16, weight=ft.FontWeight.BOLD),
                ft.Container(
                    height=260,
                    bgcolor="#11111a",
                    border_radius=12,
                    padding=5,
                    content=ft.ListView(
                        expand=True,
                        controls=[data_table],
                    ),
                ),
            ],
        ),
    )

    main_row = ft.Row(
        spacing=10,
        controls=[
            ft.Container(width=480, content=left_card),
            right_column,
        ],
    )

    page.add(
        sub_header,
        ft.Container(height=10),
        main_row,
        table_card,
    )


if __name__ == "__main__":
    ft.app(target=main)
