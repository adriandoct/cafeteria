import os
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls


def draw_sqlite_uml(output_img="uml_tablas_sqlite_urc.png"):
    """
    Genera el diagrama UML relacional (Entidad-Relación / Clases UML) de las tablas
    en SQLite (db.sqlite3) para Café URC Express.
    """
    fig, ax = plt.subplots(figsize=(28, 21), dpi=300)
    fig.patch.set_facecolor('#0B1120')
    ax.set_facecolor('#0B1120')
    ax.set_xlim(0, 28)
    ax.set_ylim(0, 21)
    ax.axis('off')

    # Paleta de colores corporativa URC
    COLOR_AUTH_HDR = '#64748B'     # Slate (auth_user)
    COLOR_USER_HDR = '#F59E0B'     # Amber (users)
    COLOR_CAT_HDR = '#10B981'      # Emerald (categories)
    COLOR_PROD_HDR = '#22C55E'     # Green (products)
    COLOR_INV_HDR = '#D97706'      # Deep Amber (inventory)
    COLOR_ORD_HDR = '#0EA5E9'      # Sky Blue (orders)
    COLOR_ITEM_HDR = '#38BDF8'     # Light Blue (order_items)
    COLOR_PAY_HDR = '#8B5CF6'      # Purple (order_payments)
    COLOR_SHIFT_HDR = '#EF4444'    # Rose Red (shifts)

    BOX_BG = '#1E293B'

    # Título Superior
    ax.text(
        14, 20.3,
        "CAFÉ URC EXPRESS: DIAGRAMA UML DE TABLAS RELACIONALES EN SQLITE (db.sqlite3)",
        fontsize=20, weight='bold', ha='center', va='center', color='#F8FAFC', fontname='DejaVu Sans'
    )
    ax.text(
        14, 19.75,
        "Universidad Rosario Castellanos • Django 6.1 ORM + SQLite3 | Llaves Primarias (BigAutoField), Claves Foráneas (FK) y Relaciones 1:1 / 1:N",
        fontsize=12, ha='center', va='center', color='#94A3B8', fontname='DejaVu Sans'
    )

    def draw_table_box(x, y, w, h, model_name, table_stereotype, fields, methods, hdr_color):
        # Cuerpo de la caja
        box = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.15",
            facecolor=BOX_BG, edgecolor='#475569', linewidth=1.6, zorder=2
        )
        ax.add_patch(box)

        # Encabezado
        hdr_h = 1.05
        hdr = FancyBboxPatch(
            (x, y + h - hdr_h), w, hdr_h,
            boxstyle="round,pad=0.02,rounding_size=0.15",
            facecolor=hdr_color, edgecolor='#475569', linewidth=1.2, zorder=3
        )
        ax.add_patch(hdr)

        ax.text(
            x + w / 2, y + h - 0.32, table_stereotype,
            fontsize=8.2, weight='bold', ha='center', va='center', color='#0F172A', zorder=4
        )
        ax.text(
            x + w / 2, y + h - 0.72, model_name,
            fontsize=11.5, weight='bold', ha='center', va='center', color='#0F172A', zorder=4
        )

        # Campos / Columnas
        curr_y = y + h - 1.38
        for f_text in fields:
            color_txt = '#FDE68A' if ('PK' in f_text or 'FK' in f_text) else '#F8FAFC'
            ax.text(
                x + 0.25, curr_y, f_text,
                fontsize=8.2, color=color_txt, fontname='DejaVu Sans', zorder=4
            )
            curr_y -= 0.31

        # Métodos / Propiedades
        if methods:
            curr_y -= 0.12
            ax.plot([x + 0.2, x + w - 0.2], [curr_y + 0.15, curr_y + 0.15], color='#475569', lw=1, zorder=4)
            for m_text in methods:
                ax.text(
                    x + 0.25, curr_y, m_text,
                    fontsize=8.0, color='#38BDF8', fontname='DejaVu Sans', weight='bold', zorder=4
                )
                curr_y -= 0.30

    # =========================================================================
    # FILA SUPERIOR: AUTENTICACIÓN, USUARIOS, TURNOS (CORTES Z)
    # =========================================================================

    # 1. Tabla Django Auth: auth_user
    draw_table_box(
        0.8, 14.3, 6.2, 4.4,
        "User (Django Auth)", "<<Tabla SQL: auth_user>>",
        [
            "[PK] id: BigAutoField",
            "• username: VARCHAR(150) [UNIQUE]",
            "• password: VARCHAR(128) [PBKDF2]",
            "• first_name: VARCHAR(150)",
            "• email: VARCHAR(254)",
            "• is_superuser: BOOL",
            "• is_staff: BOOL",
            "• is_active: BOOL",
            "• date_joined: DATETIME"
        ],
        ["+ check_password()", "+ has_perm()"],
        COLOR_AUTH_HDR
    )

    # 2. Tabla: users (Modelo Usuario)
    draw_table_box(
        9.4, 13.5, 8.2, 5.2,
        "Usuario", "<<Tabla SQL: users>>",
        [
            "[PK] id: BigAutoField",
            "[FK] user_id: BigInt [1:1 -> auth_user.id]",
            "• username: VARCHAR(100) [UNIQUE]",
            "• nombre_completo: VARCHAR(200)",
            "• email: VARCHAR(254) [UNIQUE]",
            "• matricula_urc: VARCHAR(50)",
            "• telefono: VARCHAR(30)",
            "• rol: VARCHAR(30) [cliente | cajero | admin]",
            "• turno_actual_id: VARCHAR(100) [NULL]",
            "• nivel_seguridad: INT UNSIGNED (1..5)",
            "• activo: BOOL | creado_en: DATETIME"
        ],
        ["+ es_admin: Bool", "+ es_cajero: Bool", "+ es_cliente: Bool"],
        COLOR_USER_HDR
    )

    # 3. Tabla: shifts (Modelo TurnoCorte)
    draw_table_box(
        20.0, 13.3, 7.2, 5.4,
        "TurnoCorte (Corte Z)", "<<Tabla SQL: shifts>>",
        [
            "[PK] id: BigAutoField",
            "[FK] cajero_id: BigInt [N:1 -> users.id]",
            "• fecha_apertura: DATETIME",
            "• fecha_cierre: DATETIME [NULL]",
            "• fondo_inicial: DECIMAL(10,2) [$500.00]",
            "• ventas_efectivo_sistema: DECIMAL(10,2)",
            "• ventas_mercadopago_sistema: DECIMAL(10,2)",
            "• total_esperado_caja: DECIMAL(10,2)",
            "• total_global_facturado: DECIMAL(10,2)",
            "• efectivo_declarado: DECIMAL(10,2) [Arqueo]",
            "• diferencia: DECIMAL(10,2) [Desfasaje]",
            "• estado: VARCHAR(20) [ABIERTO | CERRADO]"
        ],
        ["+ calcular_metricas_actuales()", "+ cerrar_con_arqueo_ciego(monto)"],
        COLOR_SHIFT_HDR
    )

    # =========================================================================
    # FILA MEDIA: PEDIDOS (orders), PAGOS (order_payments), PRODUCTOS (products)
    # =========================================================================

    # 4. Tabla: order_payments (Modelo PagoMercadoPago)
    draw_table_box(
        0.8, 7.3, 6.4, 4.4,
        "PagoMercadoPago", "<<Tabla SQL: order_payments>>",
        [
            "[PK] id: BigAutoField",
            "• mp_payment_id: VARCHAR(100)",
            "• metodo_pago: VARCHAR(50)",
            "  [QR_MERCADOPAGO | SALDO_CUENTA |",
            "   TARJETA | SPEI | EFECTIVO_CAJA]",
            "• estatus: VARCHAR(30)",
            "  [PENDING | APPROVED | REJECTED]",
            "• monto: DECIMAL(10,2)",
            "• fecha_pago: DATETIME [NULL]"
        ],
        ["+ __str__()"],
        COLOR_PAY_HDR
    )

    # 5. Tabla: orders (Modelo Pedido)
    draw_table_box(
        9.4, 6.5, 8.2, 5.4,
        "Pedido", "<<Tabla SQL: orders>>",
        [
            "[PK] id: BigAutoField",
            "• order_number: VARCHAR(30) [UNIQUE #URC-XXX]",
            "[FK] cliente_id: BigInt [N:1 -> users.id NULL]",
            "[FK] pago_id: BigInt [1:1 -> order_payments.id]",
            "• cliente_nombre: VARCHAR(150)",
            "• codigo_pin: VARCHAR(10) [ej. PIN-412]",
            "• estado: VARCHAR(30) [PENDING..DELIVERED]",
            "• tipo_despacho: VARCHAR(30) [Grab&Go|Cocina|Mixto]",
            "• subtotal, total: DECIMAL(10,2)",
            "• origen: VARCHAR(50) [PWA Móvil | Mostrador POS]",
            "• cajero_id: VARCHAR(100) | tiempo_espera: INT",
            "• creado_en, actualizado_en: DATETIME"
        ],
        ["+ items: QuerySet<DetalleItem>", "+ determinar_tipo_despacho()"],
        COLOR_ORD_HDR
    )

    # 6. Tabla: products (Modelo Producto)
    draw_table_box(
        20.0, 6.5, 7.2, 5.2,
        "Producto", "<<Tabla SQL: products>>",
        [
            "[PK] id: BigAutoField",
            "• sku: VARCHAR(50) [UNIQUE ej. URC-TRT-01]",
            "• nombre: VARCHAR(200)",
            "[FK] categoria_id: BigInt [N:1 -> categories.id]",
            "• precio_venta: DECIMAL(10,2)",
            "• tiempo_prep: INT UNSIGNED (Segundos)",
            "• area_despacho: VARCHAR(30) [Mostrador|Cocina]",
            "• opciones_personalizables: JSON",
            "• imagen_url: VARCHAR(300)",
            "• activo: BOOL | creado_en: DATETIME"
        ],
        ["+ es_grab_and_go: Bool"],
        COLOR_PROD_HDR
    )

    # =========================================================================
    # FILA INFERIOR: DETALLE ÍTEMS (order_items), CATEGORÍAS, INVENTARIO
    # =========================================================================

    # 7. Tabla: order_items (Modelo DetalleItem)
    draw_table_box(
        0.8, 0.8, 8.2, 4.6,
        "DetalleItem", "<<Tabla SQL: order_items>>",
        [
            "[PK] id: BigAutoField",
            "[FK] pedido_id: BigInt [N:1 -> orders.id CASCADE]",
            "• producto_id: VARCHAR(100) [Referencia ID]",
            "• sku: VARCHAR(50) [Snapshot SKU]",
            "• nombre_prod: VARCHAR(200) [Snapshot Nombre]",
            "• precio_unitario: DECIMAL(10,2) [Precio Congelado]",
            "• cantidad: INT UNSIGNED",
            "• subtotal: DECIMAL(10,2)",
            "• area_despacho: VARCHAR(30) [Cocina | Mostrador]",
            "• notas: VARCHAR(255) ['Bien dorada, con rajas']"
        ],
        ["+ __str__()"],
        COLOR_ITEM_HDR
    )

    # 8. Tabla: categories (Modelo Categoria)
    draw_table_box(
        11.2, 0.8, 6.8, 4.2,
        "Categoria", "<<Tabla SQL: categories>>",
        [
            "[PK] id: BigAutoField",
            "• nombre: VARCHAR(150)",
            "• slug: VARCHAR(150) [UNIQUE]",
            "• area_despacho: VARCHAR(30)",
            "  [Mostrador (<30s) | Cocina (KDS)]",
            "• descripcion: TEXT",
            "• icono: VARCHAR(50)",
            "• activa: BOOL"
        ],
        ["+ __str__()"],
        COLOR_CAT_HDR
    )

    # 9. Tabla: inventory (Modelo Inventario)
    draw_table_box(
        20.0, 0.8, 7.2, 4.4,
        "Inventario", "<<Tabla SQL: inventory>>",
        [
            "[PK] id: BigAutoField",
            "[FK] producto_id: BigInt [1:1 -> products.id]",
            "• stock_actual: INT UNSIGNED [Default: 50]",
            "• alerta_min: INT UNSIGNED [Default: 10]",
            "• fecha_reabastecimiento: DATETIME [NULL]",
            "• actualizado_en: DATETIME"
        ],
        [
            "+ requiere_alerta: Bool (stock <= min)",
            "+ descontar(cantidad): Bool",
            "+ reabastecer(cantidad) [SOLO ADMIN]"
        ],
        COLOR_INV_HDR
    )

    # =========================================================================
    # CONECTORES Y CARDINALIDADES SQL
    # =========================================================================

    # 1. auth_user (1) <---> (1) users
    ax.annotate(
        '', xy=(9.4, 16.5), xytext=(7.0, 16.5),
        arrowprops=dict(arrowstyle='<->', color='#F59E0B', lw=2.2)
    )
    ax.text(8.2, 16.8, "1 : 1 (OneToOne)", fontsize=9, weight='bold', ha='center', color='#FDE68A')

    # 2. users (1) ---> (0..*) shifts
    ax.annotate(
        '', xy=(20.0, 16.2), xytext=(17.6, 16.2),
        arrowprops=dict(arrowstyle='->', color='#EF4444', lw=2.2)
    )
    ax.text(18.8, 16.5, "1 : 0..* (FK)", fontsize=9, weight='bold', ha='center', color='#FCA5A5')

    # 3. users (1) ---> (0..*) orders
    ax.annotate(
        '', xy=(13.5, 11.9), xytext=(13.5, 13.5),
        arrowprops=dict(arrowstyle='<-', color='#0EA5E9', lw=2.2)
    )
    ax.text(14.8, 12.6, "1 cliente : 0..* pedidos", fontsize=9, weight='bold', ha='center', color='#38BDF8')

    # 4. orders (1) <---> (0..1) order_payments
    ax.annotate(
        '', xy=(7.2, 9.5), xytext=(9.4, 9.5),
        arrowprops=dict(arrowstyle='<->', color='#8B5CF6', lw=2.2)
    )
    ax.text(8.3, 9.85, "1 : 1 (Pago)", fontsize=9, weight='bold', ha='center', color='#C4B5FD')

    # 5. orders (1) ---> (1..*) order_items
    ax.annotate(
        '', xy=(4.9, 5.4), xytext=(11.0, 6.5),
        arrowprops=dict(arrowstyle='->', color='#38BDF8', lw=2.2)
    )
    ax.text(7.2, 6.1, "1 pedido : 1..* ítems (CASCADE)", fontsize=9, weight='bold', ha='center', color='#7DD3FC')

    # 6. categories (1) ---> (0..*) products
    ax.annotate(
        '', xy=(21.5, 6.5), xytext=(16.5, 5.0),
        arrowprops=dict(arrowstyle='->', color='#10B981', lw=2.2)
    )
    ax.text(18.2, 5.9, "1 categoría : 0..* productos", fontsize=9, weight='bold', ha='center', color='#6EE7B7')

    # 7. products (1) <---> (1) inventory
    ax.annotate(
        '', xy=(23.6, 5.2), xytext=(23.6, 6.5),
        arrowprops=dict(arrowstyle='<->', color='#D97706', lw=2.2)
    )
    ax.text(25.1, 5.8, "1 : 1 (Stock)", fontsize=9, weight='bold', ha='center', color='#FCD34D')

    # 8. Relación lógica order_items.producto_id -> products.id
    ax.plot([9.0, 20.0], [3.1, 7.2], color='#94A3B8', lw=1.4, linestyle='--')
    ax.text(14.5, 5.5, "Snapshot de Producto (producto_id / sku)", fontsize=8.5, style='italic', color='#CBD5E1', ha='center')

    plt.tight_layout()
    plt.savefig(output_img, dpi=300, facecolor='#0B1120', edgecolor='none')
    plt.close(fig)
    print(f"Diagrama UML SQLite generado exitosamente en: {output_img}")


def build_sqlite_word_document():
    # Primero generar imagen UML actualizada
    uml_img_path = "uml_tablas_sqlite_urc.png"
    draw_sqlite_uml(uml_img_path)

    doc = docx.Document()

    # Configuración de márgenes
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

    # Paleta de colores corporativos URC
    COLOR_PRIMARY = RGBColor(15, 23, 42)       # Slate 900
    COLOR_SECONDARY = RGBColor(14, 165, 233)   # Sky 500
    COLOR_AMBER = RGBColor(217, 119, 6)        # Amber 600
    COLOR_EMERALD = RGBColor(16, 185, 129)     # Emerald 500
    COLOR_ROSE = RGBColor(225, 29, 72)         # Rose 600
    COLOR_TEXT = RGBColor(51, 65, 85)          # Slate 700
    COLOR_MUTED = RGBColor(100, 116, 139)      # Slate 500

    HEX_PRIMARY = "0F172A"
    HEX_SECONDARY = "0EA5E9"
    HEX_AMBER = "D97706"
    HEX_EMERALD = "10B981"
    HEX_BG_HEADER = "1E293B"
    HEX_BG_ALT = "F8FAFC"
    HEX_BORDER = "CBD5E1"
    HEX_CALLOUT_BG = "F1F5F9"
    HEX_CODE_BG = "F8FAFC"

    # Helpers XML
    def set_cell_background(cell, hex_color):
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
        cell._tc.get_or_add_tcPr().append(shading)

    def set_cell_margins(cell, top=120, bottom=120, left=150, right=150):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            f'<w:top w:w="{top}" w:type="dxa"/>'
            f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
            f'<w:left w:w="{left}" w:type="dxa"/>'
            f'<w:right w:w="{right}" w:type="dxa"/>'
            f'</w:tcMar>'
        )
        tcPr.append(tcMar)

    def set_cell_borders(cell, top=HEX_BORDER, bottom=HEX_BORDER, left=None, right=None, sz=4):
        tcPr = cell._tc.get_or_add_tcPr()
        borders_xml = f'<w:tcBorders {nsdecls("w")}>'
        borders_xml += f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{top}"/>' if top else '<w:top w:val="none"/>'
        borders_xml += f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{bottom}"/>' if bottom else '<w:bottom w:val="none"/>'
        borders_xml += f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{left}"/>' if left else '<w:left w:val="none"/>'
        borders_xml += f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{right}"/>' if right else '<w:right w:val="none"/>'
        borders_xml += '</w:tcBorders>'
        tcPr.append(parse_xml(borders_xml))

    def add_header_h1(text, icon="📌"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True

        run_icon = p.add_run(f"{icon} ")
        run_icon.font.size = Pt(14)

        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(15)
        run.font.bold = True
        run.font.color.rgb = COLOR_PRIMARY

        p_line = doc.add_paragraph()
        p_line.paragraph_format.space_before = Pt(0)
        p_line.paragraph_format.space_after = Pt(8)
        run_line = p_line.add_run("―" * 60)
        run_line.font.size = Pt(8)
        run_line.font.color.rgb = RGBColor(203, 213, 225)

    def add_header_h2(text, badge=None):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(13)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True

        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = COLOR_AMBER

        if badge:
            run_b = p.add_run(f"  [{badge}]")
            run_b.font.size = Pt(9.5)
            run_b.font.color.rgb = COLOR_SECONDARY
            run_b.font.bold = True

    def add_p(text, bold_prefix=None, space_after=5):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15

        if bold_prefix:
            run_b = p.add_run(bold_prefix)
            run_b.font.name = "Calibri"
            run_b.font.size = Pt(10.5)
            run_b.font.bold = True
            run_b.font.color.rgb = COLOR_PRIMARY

        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(10.5)
        run.font.color.rgb = COLOR_TEXT
        return p

    def add_callout(text, title="NOTA ARQUITECTÓNICA", border_hex=HEX_AMBER):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        cell.width = Inches(6.8)
        set_cell_background(cell, HEX_CALLOUT_BG)
        set_cell_margins(cell, top=130, bottom=130, left=200, right=180)
        set_cell_borders(cell, top=HEX_BORDER, bottom=HEX_BORDER, left=border_hex, right=HEX_BORDER, sz=18)

        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        r_title = p.add_run(f"💡 {title}\n")
        r_title.font.name = "Arial"
        r_title.font.size = Pt(9.5)
        r_title.font.bold = True
        r_title.font.color.rgb = COLOR_AMBER

        r_body = p.add_run(text)
        r_body.font.name = "Calibri"
        r_body.font.size = Pt(9.5)
        r_body.font.color.rgb = COLOR_TEXT
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def add_code_box(code_str, title=None):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        cell.width = Inches(6.8)
        set_cell_background(cell, HEX_CODE_BG)
        set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
        set_cell_borders(cell, top=HEX_BORDER, bottom=HEX_BORDER, left=HEX_SECONDARY, right=HEX_BORDER, sz=14)

        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.08

        if title:
            rt = p.add_run(f"💻 {title}\n")
            rt.font.name = "Calibri"
            rt.font.size = Pt(9.5)
            rt.font.bold = True
            rt.font.color.rgb = COLOR_SECONDARY

        rc = p.add_run(code_str)
        rc.font.name = "Consolas"
        rc.font.size = Pt(8.5)
        rc.font.color.rgb = COLOR_PRIMARY
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def add_styled_table(headers, rows_data, col_widths, header_bg=HEX_BG_HEADER):
        tbl = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

        # Header
        for j, h_text in enumerate(headers):
            c = tbl.cell(0, j)
            c.width = Inches(col_widths[j])
            set_cell_background(c, header_bg)
            set_cell_margins(c, top=100, bottom=100, left=100, right=100)
            set_cell_borders(c, top=HEX_PRIMARY, bottom=HEX_PRIMARY, sz=6)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(h_text)
            r.font.name = "Calibri"
            r.font.bold = True
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor(255, 255, 255)

        # Rows
        for i, row in enumerate(rows_data, start=1):
            bg = HEX_BG_ALT if i % 2 == 1 else "FFFFFF"
            for j, val in enumerate(row):
                c = tbl.cell(i, j)
                c.width = Inches(col_widths[j])
                set_cell_background(c, bg)
                set_cell_margins(c, top=80, bottom=80, left=100, right=100)
                set_cell_borders(c, sz=3)
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                r = p.add_run(str(val))
                r.font.name = "Consolas" if j == 0 else "Calibri"
                r.font.size = Pt(8.5)
                if j == 0:
                    r.font.bold = True
                    r.font.color.rgb = COLOR_PRIMARY
                else:
                    r.font.color.rgb = COLOR_TEXT

        doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # ==============================================================================
    # PORTADA INSTITUCIONAL URC
    # ==============================================================================
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(18)
    p_meta.paragraph_format.space_after = Pt(4)
    r_inst = p_meta.add_run("UNIVERSIDAD ROSARIO CASTELLANOS\n")
    r_inst.font.name = "Arial"
    r_inst.font.size = Pt(14)
    r_inst.font.bold = True
    r_inst.font.color.rgb = COLOR_AMBER

    r_dep = p_meta.add_run("LICENCIATURA EN TECNOLOGÍAS DE INFORMACIÓN • INGENIERÍA DE SOFTWARE Y BASES DE DATOS\n")
    r_dep.font.name = "Arial"
    r_dep.font.size = Pt(9.5)
    r_dep.font.bold = True
    r_dep.font.color.rgb = COLOR_MUTED

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(20)
    p_title.paragraph_format.space_after = Pt(8)
    r_title = p_title.add_run(
        "CAFÉ URC EXPRESS:\n"
        "ARQUITECTURA DE BASE DE DATOS RELACIONAL SQLITE, DIAGRAMA UML,\n"
        "LÓGICA PASO A PASO DEL SISTEMA Y GUÍA DE INSTALACIÓN DJANGO"
    )
    r_title.font.name = "Arial"
    r_title.font.size = Pt(18)
    r_title.font.bold = True
    r_title.font.color.rgb = COLOR_PRIMARY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(4)
    p_sub.paragraph_format.space_after = Pt(20)
    r_sub = p_sub.add_run(
        "Documentación Técnica Integral: Modelo Relacional de 8 Tablas de Negocio en SQLite (db.sqlite3), "
        "Relaciones 1:1 y 1:N, Flujo Transaccional PWA / POS / KDS, Pasarela Mercado Pago, "
        "Seguridad RBAC, Procedimiento de Arqueo Ciego (Corte Z) y Configuración Completa de Django 6.1"
    )
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(11)
    r_sub.font.italic = True
    r_sub.font.color.rgb = COLOR_MUTED

    meta_rows = [
        ("Motor de Base de Datos:", "SQLite 3 Relacional (Archivo local: db.sqlite3)"),
        ("Framework Backend y ORM:", "Django 6.1.1 (django.db.backends.sqlite3 + BigAutoField)"),
        ("Tablas del Dominio:", "users, categories, products, inventory, orders, order_items, order_payments, shifts"),
        ("Módulos Interactivos:", "1) PWA Móvil Alumnos, 2) POS Cajero Mostrador, 3) Pantalla KDS Cocina, 4) Dashboard Admin"),
        ("Seguridad y Auditoría:", "Control RBAC por Rol + PIN de Retiro Seguro + Corte de Caja Z con Arqueo Ciego"),
    ]
    add_styled_table(["Componente Arquitectónico", "Especificación Técnica Implementada"], meta_rows, [2.3, 4.5])

    doc.add_page_break()

    # ==============================================================================
    # 1. DIAGNÓSTICO OPERATIVO Y PROPÓSITO DEL SISTEMA
    # ==============================================================================
    add_header_h1("1. Diagnóstico Operativo y Propósito del Sistema", icon="📊")

    add_p(
        "En la cafetería universitaria de la Universidad Rosario Castellanos (URC), los recesos entre clases duran "
        "en promedio 20 minutos. Durante esa ventana crítica, cientos de estudiantes y docentes convergen en una sola "
        "fila física donde colisionan dos tipos de pedidos con tiempos de despacho completamente distintos:"
    )
    add_p("• Pedidos 'Grab & Go' (< 30 segundos): ", bold_prefix="1. Despacho Inmediato: ")
    add_p("Aguas embotelladas, refrescos, jugos, galletas, chocolates y papas fritas que ya están listos en mostrador.")
    add_p("• Pedidos de Cocina Caliente (5 a 8 minutos): ", bold_prefix="2. Elaboración en Plancha/Cafetera: ")
    add_p("Tortas calientes a la plancha, chilaquiles verdes/rojos con pollo o huevo, baguettes al grill y cafés capuchinos/expressos.")

    add_p(
        "Al mezclar ambos flujos en una sola fila de cobro y entrega tradicional, un alumno que solo desea una botella de agua "
        "espera hasta 14 minutos detrás de comandas complejas de cocina. El sistema Café URC Express resuelve de raíz este cuello "
        "de botella desacoplando la toma de orden y el cobro digital anticipado de la preparación y entrega en barra."
    )

    add_callout(
        "IMPACTO OPERATIVO DEMOSTRADO:\n"
        "Reducción del tiempo de espera en fila de 14 minutos a MENOS DE 45 SEGUNDOS para el retiro en barra mediante "
        "pedido anticipado en la PWA Móvil, cobro automatizado Zero-Touch con Mercado Pago, enrutamiento inteligente KDS "
        "y validación con código PIN de 3 dígitos.",
        title="META DE INGENIERÍA DE PROCESOS URC",
        border_hex=HEX_EMERALD
    )

    # ==============================================================================
    # 2. DIAGRAMA UML DE LAS TABLAS EN SQLITE (db.sqlite3)
    # ==============================================================================
    add_header_h1("2. Diagrama Estructural UML de las Tablas en SQLite", icon="📐")

    add_p(
        "Al migrar la arquitectura a una base de datos relacional SQLite (db.sqlite3), todas las entidades del sistema "
        "—incluyendo las colecciones principales y los antiguos subdocumentos de detalle de ítems y pagos— fueron "
        "normalizadas como tablas SQL de primera clase gestionadas por el ORM de Django con llaves primarias "
        "autoincrementales de 64 bits (BigAutoField) e integridad referencial mediante claves foráneas (ForeignKey y OneToOneField)."
    )

    if os.path.exists(uml_img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(uml_img_path, width=Inches(6.8))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(10)
        r_cap = p_cap.add_run(
            "Figura 1: Diagrama Estructural UML de las Tablas Relacionales en SQLite (db.sqlite3) con Llaves Primarias (PK), "
            "Claves Foráneas (FK), Cardinalidades (1:1 y 1:N) y Métodos de Negocio."
        )
        r_cap.font.size = Pt(8.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = COLOR_MUTED

    add_header_h2("Convenciones Técnicas del Diagrama UML Relacional")
    add_p("• 🔑 id: BigAutoField [PK]: Llave primaria numérica autoincremental en SQLite para cada tabla.")
    add_p("• 🔗 campo_id [FK]: Clave foránea relacional con restricción de integridad en base de datos.")
    add_p("• Relaciones 1 : 1 (OneToOneField): Restricción UNIQUE sobre la columna foránea (ej. auth_user <-> users, products <-> inventory, orders <-> order_payments).")
    add_p("• Relaciones 1 : N (ForeignKey): Un registro padre se vincula con múltiples registros hijos (ej. categories -> products, orders -> order_items, users -> shifts).")

    doc.add_page_break()

    # ==============================================================================
    # 3. EXPLICACIÓN DETALLADA DE LAS RELACIONES SQL Y CARDINALIDADES
    # ==============================================================================
    add_header_h1("3. Explicación de las Relaciones entre Tablas (1:1 y 1:N)", icon="🔗")

    add_p(
        "El esquema relacional en SQLite articula 8 tablas de negocio más las tablas de autenticación de Django. "
        "Cada relación fue diseñada con una regla específica de integridad referencial (on_delete) para proteger "
        "la historia financiera y contable de la cafetería:"
    )

    add_header_h2("A. Relaciones Uno a Uno (1 : 1)", badge="OneToOneField")

    add_p(
        "Vincula cada cuenta de seguridad de Django (tabla 'auth_user', que gestiona el hash PBKDF2 de la contraseña y la sesión) "
        "con su perfil institucional en la tabla 'users' (modelo Usuario, que almacena matrícula URC, teléfono, rol y nivel de seguridad). "
        "Si se elimina el usuario base, se elimina en cascada su perfil (on_delete=models.CASCADE).",
        bold_prefix="1. auth_user ↔ users (Usuario): "
    )

    add_p(
        "Cada platillo o bebida registrado en la tabla 'products' (Producto) posee exactamente un registro de control de existencias "
        "en la tabla 'inventory' (Inventario) mediante la columna única 'producto_id'. Separar el inventario en su propia tabla "
        "permite aplicar bloqueos de permisos RBAC exclusivos para el Administrador sin bloquear la lectura pública del catálogo.",
        bold_prefix="2. products (Producto) ↔ inventory (Inventario): "
    )

    add_p(
        "Cada pedido en la tabla 'orders' (Pedido) se asocia 1 a 1 mediante 'pago_id' con su transacción financiera en la tabla "
        "'order_payments' (PagoMercadoPago). Si un registro de pago llegara a anularse, el pedido conserva su trazabilidad (on_delete=models.SET_NULL).",
        bold_prefix="3. orders (Pedido) ↔ order_payments (PagoMercadoPago): "
    )

    add_header_h2("B. Relaciones Uno a Muchos (1 : N)", badge="ForeignKey")

    add_p(
        "Una categoría del menú (ej. 'Tortas & Plancha' o 'Bebidas Grab & Go') agrupa múltiples productos en la tabla 'products' "
        "mediante la llave foránea 'categoria_id'. Utiliza on_delete=models.PROTECT para impedir que alguien borre accidentalmente "
        "una categoría que ya tiene productos activos.",
        bold_prefix="4. categories (Categoria) ➔ products (Producto) [1 : N]: "
    )

    add_p(
        "Un estudiante o docente registrado en la tabla 'users' puede realizar decenas de pedidos a lo largo del semestre en la tabla 'orders' "
        "(columna 'cliente_id'). En ventas de mostrador rápidas donde el alumno no proporciona su cuenta, 'cliente_id' permite valores NULL "
        "y utiliza on_delete=models.SET_NULL para nunca perder el historial de ingresos.",
        bold_prefix="5. users (Usuario Cliente) ➔ orders (Pedido) [1 : N]: "
    )

    add_p(
        "Una orden en la tabla 'orders' está compuesta por 1 o muchos renglones en la tabla 'order_items' (DetalleItem), vinculados "
        "por la clave foránea 'pedido_id' (related_name='detalles', on_delete=models.CASCADE). Además de vincularse al pedido, cada fila "
        "de 'order_items' congela el SKU, nombre, precio unitario vigente al momento de la compra y las notas de cocina ('Bien dorada, con rajas'), "
        "garantizando que futuros aumentos de precio en el catálogo nunca alteren los cortes de caja históricos.",
        bold_prefix="6. orders (Pedido) ➔ order_items (DetalleItem) [1 : N]: "
    )

    add_p(
        "Un usuario con rol de Cajero en la tabla 'users' puede abrir y cerrar múltiples turnos de caja a lo largo del mes en la tabla "
        "'shifts' (TurnoCorte) mediante la clave foránea 'cajero_id'. Utiliza on_delete=models.PROTECT para blindar las pólizas de Corte Z "
        "e impedir que se elimine un cajero con historial de arqueos.",
        bold_prefix="7. users (Usuario Cajero) ➔ shifts (TurnoCorte) [1 : N]: "
    )

    rel_headers = ["Tabla Origen", "Tabla Destino", "Cardinalidad", "Clave Foránea (SQLite)", "Regla on_delete", "Propósito en la Lógica"]
    rel_rows = [
        ["auth_user", "users", "1 : 1", "users.user_id", "CASCADE", "Sincronizar login Django con rol URC"],
        ["products", "inventory", "1 : 1", "inventory.producto_id", "CASCADE", "Aislar stock físico y seguridad RBAC"],
        ["order_payments", "orders", "1 : 1", "orders.pago_id", "SET_NULL", "Vincular folio de pago Mercado Pago / POS"],
        ["categories", "products", "1 : N", "products.categoria_id", "PROTECT", "Clasificar menú y definir área (Cocina/Barra)"],
        ["users (Cliente)", "orders", "1 : N", "orders.cliente_id", "SET_NULL", "Historial de comandas del alumno/docente"],
        ["orders", "order_items", "1 : N", "order_items.pedido_id", "CASCADE", "Desglose de platillos y precios congelados"],
        ["users (Cajero)", "shifts", "1 : N", "shifts.cajero_id", "PROTECT", "Auditoría de turnos y arqueos ciegos (Corte Z)"],
    ]
    add_styled_table(rel_headers, rel_rows, [1.1, 1.1, 0.75, 1.35, 0.85, 1.65])

    doc.add_page_break()

    # ==============================================================================
    # 4. DICCIONARIO DE DATOS DE LAS 8 TABLAS EN SQLITE
    # ==============================================================================
    add_header_h1("4. Diccionario de Datos de las Tablas en SQLite (db.sqlite3)", icon="🗄️")

    add_p("A continuación se documenta la estructura física columna por columna de cada una de las 8 tablas creadas en SQLite a partir de miapp/models.py:")

    # Tabla 1: users
    add_header_h2("4.1 Tabla 'users' (Modelo: Usuario)", badge="Actores y Roles RBAC")
    t_users = [
        ["id", "INTEGER (BigAutoField)", "PK, AutoIncrement", "Llave primaria única del usuario en SQLite."],
        ["user_id", "INTEGER", "FK (1:1 auth_user), NULL", "Enlace uno a uno con el usuario de autenticación de Django."],
        ["username", "VARCHAR(100)", "UNIQUE, NOT NULL", "Nombre de usuario institucional (ej. 'admin', 'cajero', 'estudiante')."],
        ["nombre_completo", "VARCHAR(200)", "NOT NULL", "Nombre completo del estudiante, docente, cajero o administrador."],
        ["email", "VARCHAR(254)", "UNIQUE, NOT NULL", "Correo institucional (@urc.edu.mx)."],
        ["matricula_urc", "VARCHAR(50)", "Opcional", "Matrícula oficial URC (ej. 'URC-2024-0412')."],
        ["telefono", "VARCHAR(30)", "Opcional", "Teléfono móvil para contacto y notificaciones."],
        ["rol", "VARCHAR(30)", "Default: 'cliente'", "Define permisos RBAC: 'cliente', 'cajero' o 'admin'."],
        ["turno_actual_id", "VARCHAR(100)", "NULL", "Identificador del turno abierto si el usuario es cajero."],
        ["nivel_seguridad", "INTEGER UNSIGNED", "Default: 1", "Nivel jerárquico (1=Cliente, 2=Cajero, 5=Administrador General)."],
        ["activo", "BOOL", "Default: True", "Indica si el perfil está habilitado para operar."],
        ["creado_en", "DATETIME", "AutoNowAdd", "Fecha y hora exacta de alta del registro."],
    ]
    add_styled_table(["Columna SQL", "Tipo de Dato", "Restricciones", "Descripción Funcional"], t_users, [1.4, 1.4, 1.4, 2.6])

    # Tabla 2: categories
    add_header_h2("4.2 Tabla 'categories' (Modelo: Categoria)", badge="Ruteo de Áreas")
    t_cats = [
        ["id", "INTEGER (BigAutoField)", "PK, AutoIncrement", "Llave primaria de la categoría."],
        ["nombre", "VARCHAR(150)", "NOT NULL", "Nombre comercial (ej. 'Tortas & Plancha', 'Bebidas Grab & Go')."],
        ["slug", "VARCHAR(150)", "UNIQUE, NOT NULL", "Identificador URL amigable (ej. 'tortas-plancha')."],
        ["area_despacho", "VARCHAR(30)", "Default: 'Mostrador'", "'Mostrador' (Grab & Go < 30s) o 'Cocina' (Plancha KDS)."],
        ["descripcion", "TEXT", "Opcional", "Descripción de la línea de alimentos o bebidas."],
        ["icono", "VARCHAR(50)", "Default: 'bi-tag'", "Clase CSS de Bootstrap Icons para la interfaz."],
        ["activa", "BOOL", "Default: True", "Muestra u oculta la categoría en la PWA del alumno."],
    ]
    add_styled_table(["Columna SQL", "Tipo de Dato", "Restricciones", "Descripción Funcional"], t_cats, [1.4, 1.4, 1.4, 2.6])

    # Tabla 3: products
    add_header_h2("4.3 Tabla 'products' (Modelo: Producto)", badge="Catálogo Maestro")
    t_prods = [
        ["id", "INTEGER (BigAutoField)", "PK, AutoIncrement", "Llave primaria del producto."],
        ["sku", "VARCHAR(50)", "UNIQUE, NOT NULL", "Código SKU único (ej. 'URC-TRT-01', 'URC-BEB-01')."],
        ["nombre", "VARCHAR(200)", "NOT NULL", "Nombre del alimento o bebida."],
        ["descripcion", "TEXT", "Opcional", "Detalle de ingredientes y preparación."],
        ["categoria_id", "INTEGER", "FK -> categories.id", "Categoría a la que pertenece (on_delete=PROTECT)."],
        ["precio_venta", "DECIMAL(10,2)", "NOT NULL", "Precio unitario de venta en pesos mexicanos ($ MXN)."],
        ["tiempo_prep", "INTEGER UNSIGNED", "Default: 30", "Tiempo estimado de preparación en segundos (ej. 15s vs 420s)."],
        ["area_despacho", "VARCHAR(30)", "Default: 'Mostrador'", "Área que prepara el ítem: 'Mostrador' o 'Cocina'."],
        ["opciones_personalizables", "JSON", "Default: []", "Lista JSON de extras/notas (['Bien dorada', 'Con rajas'])."],
        ["imagen_url", "VARCHAR(300)", "Opcional", "URL de fotografía o emoji del producto."],
        ["activo", "BOOL", "Default: True", "Habilitado para venta en PWA y POS."],
        ["creado_en / actualizado_en", "DATETIME", "AutoNow", "Timestamps de auditoría de catálogo."],
    ]
    add_styled_table(["Columna SQL", "Tipo de Dato", "Restricciones", "Descripción Funcional"], t_prods, [1.4, 1.4, 1.4, 2.6])

    # Tabla 4: inventory
    add_header_h2("4.4 Tabla 'inventory' (Modelo: Inventario)", badge="Blindaje RBAC Admin")
    t_inv = [
        ["id", "INTEGER (BigAutoField)", "PK, AutoIncrement", "Llave primaria del registro de inventario."],
        ["producto_id", "INTEGER", "FK 1:1 -> products.id", "Relación única 1 a 1 con el producto del catálogo."],
        ["stock_actual", "INTEGER UNSIGNED", "Default: 50", "Existencias físicas disponibles en tiempo real."],
        ["alerta_min", "INTEGER UNSIGNED", "Default: 10", "Punto de reorden; si stock_actual <= alerta_min activa alerta."],
        ["fecha_reabastecimiento", "DATETIME", "NULL", "Última fecha en que el Administrador ingresó mercancía."],
        ["actualizado_en", "DATETIME", "AutoNow", "Fecha/hora del último movimiento o descuento de stock."],
    ]
    add_styled_table(["Columna SQL", "Tipo de Dato", "Restricciones", "Descripción Funcional"], t_inv, [1.4, 1.4, 1.4, 2.6])

    # Tabla 5: orders
    add_header_h2("4.5 Tabla 'orders' (Modelo: Pedido)", badge="Comandas y Máquina de Estados")
    t_orders = [
        ["id", "INTEGER (BigAutoField)", "PK, AutoIncrement", "Llave primaria de la orden."],
        ["order_number", "VARCHAR(30)", "UNIQUE, NOT NULL", "Folio secuencial de turno (ej. '#URC-101', '#URC-102')."],
        ["cliente_id", "INTEGER", "FK -> users.id, NULL", "Cliente que ordenó (NULL si es venta anónima en mostrador)."],
        ["pago_id", "INTEGER", "FK 1:1 -> order_payments", "Enlace 1 a 1 con el registro de pago de la orden."],
        ["cliente_nombre", "VARCHAR(150)", "Opcional", "Nombre para llamado en barra (ej. 'Valeria Gómez')."],
        ["codigo_pin", "VARCHAR(10)", "NOT NULL", "PIN de seguridad de 3 dígitos para retiro en barra (ej. 'PIN-412')."],
        ["estado", "VARCHAR(30)", "Default: 'PENDING_PAYMENT'", "PENDING_PAYMENT, PAID, IN_PREPARATION, READY_FOR_PICKUP, DELIVERED, CANCELLED."],
        ["tipo_despacho", "VARCHAR(30)", "Default: 'Grab & Go'", "Ruta calculada: 'Grab & Go', 'Cocina Caliente' o 'Mixto'."],
        ["subtotal / total", "DECIMAL(10,2)", "Default: 0.00", "Importe total de la comanda en MXN."],
        ["origen", "VARCHAR(50)", "Default: 'PWA Móvil'", "Canal de venta: 'PWA Móvil' o 'Mostrador POS'."],
        ["cajero_id", "VARCHAR(100)", "NULL", "ID del cajero si fue cobrado presencialmente en caja."],
        ["tiempo_espera_estimado", "INTEGER UNSIGNED", "Default: 1", "Tiempo estimado de espera en minutos."],
        ["creado_en / actualizado_en", "DATETIME", "AutoNow", "Timestamps para temporizador KDS y corte de turno."],
    ]
    add_styled_table(["Columna SQL", "Tipo de Dato", "Restricciones", "Descripción Funcional"], t_orders, [1.4, 1.4, 1.4, 2.6])

    # Tabla 6: order_items
    add_header_h2("4.6 Tabla 'order_items' (Modelo: DetalleItem)", badge="Relación 1:N con Pedido")
    t_items = [
        ["id", "INTEGER (BigAutoField)", "PK, AutoIncrement", "Llave primaria del renglón de detalle."],
        ["pedido_id", "INTEGER", "FK -> orders.id CASCADE", "Clave foránea hacia el Pedido padre."],
        ["producto_id", "VARCHAR(100)", "NOT NULL", "ID de referencia del producto vendido."],
        ["sku", "VARCHAR(50)", "NOT NULL", "SKU congelado al momento de la venta."],
        ["nombre_prod", "VARCHAR(200)", "NOT NULL", "Nombre del producto congelado en el ticket."],
        ["precio_unitario", "DECIMAL(10,2)", "NOT NULL", "Precio unitario histórico inmutable."],
        ["cantidad", "INTEGER UNSIGNED", "Default: 1", "Cantidad de unidades compradas de este ítem."],
        ["subtotal", "DECIMAL(10,2)", "NOT NULL", "Resultado de precio_unitario * cantidad."],
        ["area_despacho", "VARCHAR(30)", "Default: 'Mostrador'", "'Cocina' o 'Mostrador' para ruteo KDS."],
        ["notas", "VARCHAR(255)", "Opcional", "Instrucciones de preparación (ej. 'Bien dorada, con rajas')."],
    ]
    add_styled_table(["Columna SQL", "Tipo de Dato", "Restricciones", "Descripción Funcional"], t_items, [1.4, 1.4, 1.4, 2.6])

    # Tabla 7: order_payments
    add_header_h2("4.7 Tabla 'order_payments' (Modelo: PagoMercadoPago)", badge="Relación 1:1 con Pedido")
    t_pays = [
        ["id", "INTEGER (BigAutoField)", "PK, AutoIncrement", "Llave primaria del pago."],
        ["mp_payment_id", "VARCHAR(100)", "NOT NULL", "Folio de transacción Mercado Pago o POS (ej. 'MP-20261021-99812')."],
        ["metodo_pago", "VARCHAR(50)", "Default: 'QR_MERCADOPAGO'", "QR_MERCADOPAGO, SALDO_CUENTA, TARJETA_DEBITO_CREDITO, TRANSFERENCIA_SPEI, EFECTIVO_CAJA."],
        ["estatus", "VARCHAR(30)", "Default: 'PENDING'", "Estado de conciliación: 'PENDING', 'APPROVED' o 'REJECTED'."],
        ["monto", "DECIMAL(10,2)", "Default: 0.00", "Monto total autorizado en la transacción."],
        ["fecha_pago", "DATETIME", "NULL", "Timestamp exacto de autorización del webhook o cobro en caja."],
    ]
    add_styled_table(["Columna SQL", "Tipo de Dato", "Restricciones", "Descripción Funcional"], t_pays, [1.4, 1.4, 1.4, 2.6])

    # Tabla 8: shifts
    add_header_h2("4.8 Tabla 'shifts' (Modelo: TurnoCorte)", badge="Cortes Z y Arqueo Ciego")
    t_shifts = [
        ["id", "INTEGER (BigAutoField)", "PK, AutoIncrement", "Llave primaria del turno de caja."],
        ["cajero_id", "INTEGER", "FK -> users.id PROTECT", "Cajero responsable de la apertura y cierre del turno."],
        ["fecha_apertura / cierre", "DATETIME", "AutoNowAdd / NULL", "Ventana de tiempo que comprende el turno operativo."],
        ["fondo_inicial", "DECIMAL(10,2)", "Default: 500.00", "Fondo fijo de caja chica entregado al iniciar turno."],
        ["ventas_efectivo_sistema", "DECIMAL(10,2)", "Default: 0.00", "Total de ventas en efectivo calculado por el sistema."],
        ["ventas_mercadopago_sistema", "DECIMAL(10,2)", "Default: 0.00", "Total de pagos digitales Mercado Pago en el turno."],
        ["total_esperado_caja", "DECIMAL(10,2)", "Default: 500.00", "Fórmula: fondo_inicial + ventas_efectivo_sistema."],
        ["total_global_facturado", "DECIMAL(10,2)", "Default: 0.00", "Fórmula: ventas_efectivo_sistema + ventas_mercadopago_sistema."],
        ["efectivo_declarado", "DECIMAL(10,2)", "NULL", "Monto físico contado e ingresado a ciegas por el cajero."],
        ["diferencia", "DECIMAL(10,2)", "Default: 0.00", "Fórmula: efectivo_declarado - total_esperado_caja (Faltante/Sobrante)."],
        ["estado", "VARCHAR(20)", "Default: 'ABIERTO'", "'ABIERTO' (en curso) o 'CERRADO' (Póliza Corte Z sellada)."],
        ["notas_arqueo", "TEXT", "Opcional", "Observaciones registradas al momento del cierre."],
    ]
    add_styled_table(["Columna SQL", "Tipo de Dato", "Restricciones", "Descripción Funcional"], t_shifts, [1.4, 1.4, 1.4, 2.6])

    doc.add_page_break()

    # ==============================================================================
    # 5. LÓGICA COMPLETA Y PROCESO DEL SISTEMA PASO A PASO
    # ==============================================================================
    add_header_h1("5. Proceso y Lógica del Sistema Paso a Paso (End-to-End)", icon="⚙️")

    add_p(
        "El núcleo operativo de Café URC Express está programado en miapp/models.py y miapp/views.py. "
        "A continuación se explica paso a paso cómo interactúan las vistas, los endpoints JSON y las tablas SQLite "
        "en cada etapa del flujo de negocio:"
    )

    add_header_h2("Paso 1: Autenticación e Identificación de Rol (RBAC)")
    add_p(
        "1. El usuario ingresa sus credenciales en '/login/' (vista login_view) o utiliza la barra de demostración rápida "
        "('/demo/rol/<nuevo_rol>/').\n"
        "2. La función helper get_user_role(user) verifica el objeto auth.User y consulta su relación 1:1 en la tabla 'users' (user.perfil.rol).\n"
        "3. Redirección inteligente según rol:\n"
        "   • Si es 'cliente' (Estudiante/Docente) ➔ Redirige a '/' (Menú PWA Anticolas).\n"
        "   • Si es 'cajero' ➔ Redirige a '/caja/' (Módulo POS y Arqueo Ciego).\n"
        "   • Si es 'admin' ➔ Redirige a '/admin-panel/' (Dashboard Ejecutivo y Control de Inventario)."
    )

    add_header_h2("Paso 2: Pedido Anticipado del Alumno en la PWA Móvil")
    add_p(
        "1. En la vista menu_cliente ('/'), el sistema consulta las tablas 'categories', 'products' e 'inventory' para mostrar "
        "el catálogo interactivo con tiempos de preparación en segundos y etiquetas 'Grab & Go (< 30s)' vs 'Plancha / Cocina'.\n"
        "2. El alumno selecciona sus productos, elige opciones personalizables (chips JSON como 'Bien dorada', 'Con rajas') "
        "y pulsa 'Pagar con Mercado Pago'.\n"
        "3. Se invoca vía POST el endpoint '/api/pedido/crear/' (api_crear_pedido_cliente), el cual ejecuta la siguiente lógica:"
    )
    add_p(
        "   a) Calcula el número de turno secuencial consultando el último registro de la tabla 'orders' (ej. #URC-104).\n"
        "   b) Genera un código PIN aleatorio de 3 dígitos (ej. PIN-412) para el retiro seguro en barra.\n"
        "   c) Recorre los ítems solicitados, congela su precio actual y ejecuta el Algoritmo de Segregación (Routing):\n"
        "      - Solo ítems de 'Mostrador' ➔ tipo_despacho = 'Grab & Go'.\n"
        "      - Solo ítems de 'Cocina' ➔ tipo_despacho = 'Cocina Caliente'.\n"
        "      - Combinación de ambos ➔ tipo_despacho = 'Mixto'.\n"
        "   d) Inserta primero el registro en la tabla 'order_payments' con estatus 'PENDING', luego crea la fila maestra en "
        "'orders' con estado 'PENDING_PAYMENT', y finalmente inserta cada renglón en la tabla 'order_items' vinculado por pedido_id."
    )

    add_header_h2("Paso 3: Pasarela Mercado Pago y Automatización Zero-Touch (Webhook)")
    add_p(
        "1. Al confirmarse el pago por QR, Saldo en Cuenta o Tarjeta, se dispara el endpoint '/api/mercadopago/webhook/' (api_webhook_mercadopago).\n"
        "2. El servidor localiza el pedido en la tabla 'orders' (por id o por pago__mp_payment_id).\n"
        "3. Actualiza la fila correspondiente en 'order_payments' a estatus = 'APPROVED' y registra fecha_pago = timezone.now().\n"
        "4. Cambia el estado del pedido en 'orders' de 'PENDING_PAYMENT' a 'PAID' (En Cola de Preparación).\n"
        "5. Recorre los ítems del pedido en 'order_items', localiza cada producto en la tabla 'inventory' y ejecuta inv.descontar(cantidad), "
        "restando atómicamente las unidades vendidas del stock físico."
    )

    add_header_h2("Paso 4: Venta Presencial en el Punto de Venta (POS Cajero)")
    add_p(
        "1. Cuando un alumno acude directamente a pagar en efectivo o terminal TPV en mostrador, el Cajero utiliza '/caja/' (modulo_cajero).\n"
        "2. Al abrir esta vista, el sistema verifica en la tabla 'shifts' si el cajero tiene un turno 'ABIERTO'; si no existe, le abre "
        "automáticamente uno con un fondo inicial de $500.00 MXN.\n"
        "3. Al cobrar ('/api/pos/venta/'), el backend verifica primero en la tabla 'inventory' que exista stock suficiente de cada producto.\n"
        "4. Si hay existencias, descuenta el stock, crea el pago en 'order_payments' con estatus 'APPROVED' (método 'EFECTIVO_CAJA' o 'TARJETA_TPV'), "
        "crea el pedido en 'orders' directamente en estado 'PAID' con origen='Mostrador POS', e inserta sus detalles en 'order_items'.\n"
        "5. Emite en pantalla el ticket con el número de turno (#URC-XXX) y el código PIN para que el alumno retire en barra."
    )

    add_header_h2("Paso 5: Pantalla KDS Cocina, Despacho Segregado y Retiro con PIN")
    add_p(
        "1. El monitor '/kds/' (pantalla_kds) consulta en tiempo real la tabla 'orders' (con prefetch_related('detalles') hacia 'order_items') "
        "filtrando los pedidos activos ('PAID', 'IN_PREPARATION', 'READY_FOR_PICKUP').\n"
        "2. Divide la pantalla en 3 columnas operativas:\n"
        "   • Columna 1 (Mostrador Express < 30s): Comandas con tipo_despacho = 'Grab & Go'.\n"
        "   • Columna 2 (Cocina Caliente & Plancha): Comandas con tipo_despacho = 'Cocina Caliente' o 'Mixto', mostrando en resaltado ámbar las notas ('Bien dorada, con rajas').\n"
        "   • Columna 3 (¡Listas para Retiro en Barra!): Comandas en estado 'READY_FOR_PICKUP'.\n"
        "3. Cuando el cocinero toma una orden, pulsa 'A la Plancha' ('/api/kds/actualizar/') y el estado pasa a 'IN_PREPARATION'.\n"
        "4. Al terminar de preparar, pulsa '¡Listo!', cambiando el estado a 'READY_FOR_PICKUP' y activando una alerta sonora (Web Audio API).\n"
        "5. Para entregar el pedido ('DELIVERED'), el sistema solicita el código PIN que presenta el alumno. El backend compara el PIN ingresado "
        "contra pedido.codigo_pin en la tabla 'orders'; si no coincide, rechaza la entrega con HTTP 400."
    )

    add_header_h2("Paso 6: Corte de Caja (Corte Z) con Procedimiento de Arqueo Ciego")
    add_p(
        "1. Al finalizar su jornada, el cajero pulsa 'Corte Z (Arqueo Ciego)' en el POS.\n"
        "2. A diferencia de un sistema tradicional, la interfaz NO muestra cuánto efectivo debería haber en caja. El cajero debe contar "
        "físicamente los billetes y monedas e ingresar el monto a ciegas.\n"
        "3. El endpoint '/api/corte-z/arqueo/' invoca turno.cerrar_con_arqueo_ciego(efectivo_declarado), el cual ejecuta en SQLite:\n"
        "   • Consulta en 'orders' y 'order_payments' todas las órdenes pagadas desde fecha_apertura.\n"
        "   • Suma en ventas_efectivo_sistema los pagos 'EFECTIVO_CAJA' y en ventas_mercadopago_sistema los pagos digitales.\n"
        "   • Calcula: total_esperado_caja = fondo_inicial ($500.00) + ventas_efectivo_sistema.\n"
        "   • Calcula el desfasaje: diferencia = efectivo_declarado - total_esperado_caja.\n"
        "     - Si diferencia == 0: Cuadre Exacto ($0.00).\n"
        "     - Si diferencia > 0: Sobrante de caja.\n"
        "     - Si diferencia < 0: Faltante de caja.\n"
        "   • Sella el registro en la tabla 'shifts' con estado = 'CERRADO' y fecha_cierre = timezone.now()."
    )

    add_header_h2("Paso 7: Panel Ejecutivo del Administrador y Blindaje de Inventario")
    add_p(
        "1. En '/admin-panel/' (admin_dashboard), exclusivo para el rol 'admin', se consolidan los KPIs financieros globales, "
        "el listado completo de la tabla 'inventory' y la auditoría de todos los turnos en la tabla 'shifts'.\n"
        "2. Si un producto tiene stock_actual <= alerta_min (ej. Chocolate Hershey's con 7 unidades <= 10), despliega una alerta crítica roja.\n"
        "3. El administrador puede reabastecer existencias con un clic ('/api/inventario/reabastecer/'), ejecutando inv.reabastecer(cantidad) "
        "en la tabla 'inventory'. Si un cajero o cliente intenta llamar a este endpoint o entrar a Inventario en Django Admin, recibe un bloqueo 403 Forbidden."
    )

    doc.add_page_break()

    # ==============================================================================
    # 6. MATRIZ DE ROLES Y SEGURIDAD RBAC
    # ==============================================================================
    add_header_h1("6. Matriz de Roles y Seguridad (RBAC)", icon="🛡️")

    add_p("El control de acceso basado en roles se aplica tanto en las vistas de usuario como en los endpoints API y en el panel Django Admin (miapp/admin.py):")

    rbac_headers = ["Acción / Módulo del Sistema", "Cliente (Alumno/Docente)", "Cajero (POS Mostrador)", "Administrador General"]
    rbac_rows = [
        ["Explorar menú PWA y personalizar orden", "✅ Permitido", "✅ Permitido", "✅ Permitido"],
        ["Ordenar y pagar con Mercado Pago (QR/App)", "✅ Permitido", "✅ Permitido", "✅ Permitido"],
        ["Cobrar ventas presenciales en POS (/caja/)", "❌ Denegado (403)", "✅ Permitido", "✅ Permitido"],
        ["Operar pantalla KDS y validar PIN de entrega", "❌ Solo lectura", "✅ Permitido", "✅ Permitido"],
        ["Realizar Corte de Caja Z (Arqueo Ciego)", "❌ Denegado (403)", "✅ Permitido (A ciegas)", "✅ Permitido"],
        ["Ver stock físico y reabastecer Inventario", "❌ Denegado (403)", "🚫 BLOQUEADO (UI/API/Admin)", "✅ Exclusivo Admin"],
        ["Crear o modificar precios de Productos", "❌ Denegado (403)", "🚫 BLOQUEADO (Solo lectura)", "✅ Exclusivo Admin"],
        ["Auditar todos los Cortes Z y desfasajes", "❌ Denegado (403)", "❌ Denegado (403)", "✅ Exclusivo Admin"],
    ]
    add_styled_table(rbac_headers, rbac_rows, [2.3, 1.5, 1.5, 1.5])

    # ==============================================================================
    # 7. INSTALACIÓN DE DJANGO, CONFIGURACIÓN SQLITE Y EJECUCIÓN PASO A PASO
    # ==============================================================================
    add_header_h1("7. Instalación de Django, Configuración SQLite y Puesta en Marcha", icon="🚀")

    add_p(
        "A continuación se documenta el procedimiento técnico completo desde cero para instalar el entorno, "
        "configurar Django 6.1 con SQLite3, ejecutar las migraciones relacionales, poblar la base de datos y levantar el servidor:"
    )

    add_header_h2("7.1 Creación del Entorno Virtual e Instalación de Paquetes")
    add_code_box(
        "# 1. Situarse en el directorio raíz del proyecto\n"
        "cd \"c:\\Users\\Dell Latitude i7 8th\\Documents\\Universidad Rosario Castellanos\\PROYECTOS PYTHON\\Tiempos de Espera Cafeteria - SQL\"\n\n"
        "# 2. Crear el entorno virtual aislado (.venv)\n"
        "python -m venv .venv\n\n"
        "# 3. Activar el entorno virtual en PowerShell\n"
        ".\\.venv\\Scripts\\Activate.ps1\n\n"
        "# 4. Instalar Django y dependencias desde requirements.txt\n"
        "pip install -r requirements.txt",
        title="Comandos de instalación en terminal PowerShell"
    )

    add_header_h2("7.2 Configuración de Base de Datos SQLite en config/settings.py")
    add_p(
        "En el archivo 'config/settings.py' se configura el motor relacional nativo 'django.db.backends.sqlite3' "
        "apuntando al archivo local 'db.sqlite3' y definiendo 'BigAutoField' como llave primaria predeterminada:"
    )
    add_code_box(
        "# config/settings.py\n"
        "from pathlib import Path\n"
        "BASE_DIR = Path(__file__).resolve().parent.parent\n\n"
        "INSTALLED_APPS = [\n"
        "    'django.contrib.admin',\n"
        "    'django.contrib.auth',\n"
        "    'django.contrib.contenttypes',\n"
        "    'django.contrib.sessions',\n"
        "    'django.contrib.messages',\n"
        "    'django.contrib.staticfiles',\n"
        "    'miapp.apps.MiappConfig',\n"
        "]\n\n"
        "DATABASES = {\n"
        "    'default': {\n"
        "        'ENGINE': 'django.db.backends.sqlite3',\n"
        "        'NAME': BASE_DIR / 'db.sqlite3',\n"
        "    },\n"
        "}\n\n"
        "DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'\n"
        "LANGUAGE_CODE = 'es-es'\n"
        "TIME_ZONE = 'UTC'",
        title="Configuración relacional en config/settings.py"
    )

    add_header_h2("7.3 Generación y Aplicación de Migraciones a SQLite")
    add_p(
        "Con los modelos definidos en 'miapp/models.py', se generan los archivos de migración y se construyen físicamente "
        "todas las tablas relacionales e índices dentro de 'db.sqlite3':"
    )
    add_code_box(
        "# 1. Generar el esquema de migración inicial para las 8 tablas de miapp\n"
        ".\\.venv\\Scripts\\python.exe manage.py makemigrations miapp\n\n"
        "# 2. Crear todas las tablas en db.sqlite3 (auth, admin, sessions y miapp)\n"
        ".\\.venv\\Scripts\\python.exe manage.py migrate",
        title="Creación de tablas en db.sqlite3"
    )

    add_header_h2("7.4 Carga de Datos Maestros Iniciales (Semilla de Datos)")
    add_p(
        "El script 'poblar_cafeteria.py' crea automáticamente los 4 usuarios de prueba (admin, cajero, estudiante, docente), "
        "las 6 categorías, los 15 productos con sus fotografías y tiempos de preparación, sus registros de inventario "
        "(incluyendo un producto con stock crítico de 7 unidades para demostración), un turno de caja abierto y 3 comandas de muestra:"
    )
    add_code_box(
        ".\\.venv\\Scripts\\python.exe poblar_cafeteria.py",
        title="Poblado automático de db.sqlite3"
    )

    add_header_h2("7.5 Ejecución del Servidor y Accesos del Sistema")
    add_code_box(
        ".\\.venv\\Scripts\\python.exe manage.py runserver 8000",
        title="Iniciar servidor de desarrollo en puerto 8000"
    )

    urls_rows = [
        ["http://127.0.0.1:8000/", "Menú Alumno (PWA Móvil Anticolas & Checkout Mercado Pago)"],
        ["http://127.0.0.1:8000/caja/", "Punto de Venta Mostrador (POS Cajero & Corte Z con Arqueo Ciego)"],
        ["http://127.0.0.1:8000/kds/", "Pantalla KDS Cocina Caliente, Mostrador Express y Entrega con PIN"],
        ["http://127.0.0.1:8000/admin-panel/", "Panel Ejecutivo del Administrador General, Alertas de Stock y Auditoría"],
        ["http://127.0.0.1:8000/admin/", "Django Admin Relacional (Gestión directa de las 8 tablas SQLite)"],
        ["http://127.0.0.1:8000/login/", "Pantalla de Inicio de Sesión Institucional URC"],
    ]
    add_styled_table(["URL Local", "Módulo del Sistema"], urls_rows, [2.5, 4.3])

    creds_rows = [
        ["admin", "admin1234", "Administrador General", "Control total, reabastecimiento de inventario y auditoría de Cortes Z"],
        ["cajero", "cajero1234", "Cajero (POS)", "Cobro en mostrador, KDS y cierre de turno con Arqueo Ciego"],
        ["estudiante", "estudiante1234", "Cliente (Estudiante)", "Pedido anticipado en PWA, pago Mercado Pago y rastreo con PIN"],
        ["docente", "docente1234", "Cliente (Docente)", "Pedido anticipado en PWA, pago Mercado Pago y rastreo con PIN"],
    ]
    add_styled_table(["Usuario", "Contraseña", "Rol Asignado", "Alcance y Permisos"], creds_rows, [1.2, 1.2, 1.6, 2.8])

    # Guardar en un nuevo archivo claro y también actualizar el documento principal del proyecto
    out_main = "Documentacion_Integral_SQLite_UML_Cafe_URC_Express.docx"
    out_legacy = "Documentacion_Analisis_Cafe_URC_Express.docx"
    doc.save(out_main)
    doc.save(out_legacy)
    print(f"Documento Word creado exitosamente en: {out_main} ({os.path.getsize(out_main)} bytes)")
    print(f"Copia actualizada guardada en: {out_legacy}")


if __name__ == '__main__':
    build_sqlite_word_document()
