"""Формує «Архітектурний опис системи» (PDF) з текстом та UML-діаграмами."""
import os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle
from reportlab.lib import colors

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", F + "DejaVuSans-Bold.ttf"))
H1 = ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=19, spaceAfter=6, alignment=1)
H2 = ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=14, spaceBefore=6, spaceAfter=3)
P = ParagraphStyle("p", fontName="DV", fontSize=9.6, leading=12.6, spaceAfter=3)
C = ParagraphStyle("c", fontName="DV", fontSize=8.5, leading=10, alignment=1, textColor=colors.grey)

imgdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task5-architecture-description", "Architecture_description.pdf")


def img(name, maxw=17 * cm, maxh=23 * cm):
    from PIL import Image as PI
    w, h = PI.open(os.path.join(imgdir, name)).size
    k = min(maxw / w, maxh / h)
    return Image(os.path.join(imgdir, name), w * k, h * k)


s = []
s.append(Paragraph("Архітектурний опис системи бронювання квитків", H1))
s.append(Paragraph("Дисципліна «Архітектура та проєктування ПЗ». Виконав: Голуб В.А., група КН-4, НТУ", C))
s.append(Paragraph("1. Мета проєкту", H2))
s.append(Paragraph("Створити онлайн-систему, у якій клієнт може переглянути афішу подій (концерти, вистави, кіносеанси), "
                   "обрати місця на схемі залу, забронювати й оплатити квитки та отримати електронний квиток з QR-кодом. "
                   "Адміністратор керує подіями, залами й цінами. Система має запобігати подвійному продажу місця "
                   "(тимчасове блокування місць на 15 хв) і бути простою для супроводу та масштабування.", P))
s.append(Paragraph("2. Тип архітектури", H2))
s.append(Paragraph("Обрано <b>клієнт-серверну</b> архітектуру, у якій сервер побудовано як <b>багатошарову (Layered)</b> "
                   "систему з трьома шарами: Presentation → Business Logic → Data Access. Залежності спрямовані лише "
                   "згори вниз, кожен шар звертається тільки до сусіднього нижнього шару через інтерфейси. "
                   "<b>Обґрунтування:</b> предметна область невелика й транзакційна (CRUD + правила бронювання), тому "
                   "мікросервіси дали б зайву складність. Шари дозволяють окремо тестувати бізнес-правила, "
                   "замінити БД чи платіжного провайдера без змін у логіці й додати мобільний клієнт до того самого REST API.", P))
s.append(Paragraph("3. Основні компоненти", H2))
rows = [
    ["Шар / компонент", "Відповідальність"],
    ["Presentation: WebClient, MobileApp, REST API Controllers", "UI, валідація вводу, HTTP/JSON, мапінг DTO"],
    ["Business Logic: EventService, BookingService, PaymentService, NotificationService",
     "правила бронювання (≤10 місць, резерв 15 хв), розрахунок суми, стани бронювання, сповіщення"],
    ["Data Access: EventRepository, BookingRepository, PaymentGatewayAdapter",
     "SQL-запити до PostgreSQL, транзакції, інтеграція з платіжним шлюзом"],
    ["Зовнішні системи: PostgreSQL, платіжний шлюз", "зберігання даних, проведення оплат"],
];
TP = ParagraphStyle("tp", fontName="DV", fontSize=8.6, leading=10.5)
rows = [[Paragraph(x, TP) for x in r] for r in rows]
t = Table(rows, colWidths=[7.6 * cm, 9.4 * cm])
t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "DV", 8.6), ("FONT", (0, 0), (-1, 0), "DVB", 8.8),
                       ("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF2FF")),
                       ("VALIGN", (0, 0), (-1, -1), "TOP")]))
s.append(t)
s.append(Paragraph("4. UML-діаграми (з попередніх завдань) та короткі пояснення", H2))
s.append(Paragraph("• <b>Class Diagram</b> — 9 класів: Користувач (абстрактний) з нащадками Клієнт і Адміністратор (наслідування); "
                   "Зал складається з Місць (композиція), Подія проходить у Залі (агрегація); Бронювання містить Квитки "
                   "(композиція) і пов'язане з Клієнтом, Подією та Оплатою (асоціації).<br/>"
                   "• <b>Component Diagram</b> — три шари та залежності між компонентами.<br/>"
                   "• <b>Use Case + Sequence</b> — функція «Забронювати квиток»: актори Клієнт, Адміністратор, Платіжна система; "
                   "послідовність WebClient → BookingController → BookingService → BookingRepository / PaymentGateway.<br/>"
                   "• <b>State Machine</b> — стани Бронювання: Створено → Очікує оплати → Оплачено → Використано, а також "
                   "Скасовано (таймаут або відмова) і Повернено (повернення коштів).", P))
s.append(Paragraph("5. Висновок", H2))
s.append(Paragraph("Шарова клієнт-серверна архітектура покриває функціональні вимоги системи бронювання, ізолює бізнес-правила "
                   "від інфраструктури і дає змогу поступово масштабувати систему (горизонтально — кількома екземплярами API "
                   "за балансувальником; функціонально — винесенням платежів або сповіщень в окремі сервіси).", P))
s.append(PageBreak())
for name, cap in [("ov.png", "Рис. 1. Архітектурний підхід: клієнт-сервер + шари"),
                  ("cl.png", "Рис. 2. UML Class Diagram"),
                  ("co.png", "Рис. 3. UML Component Diagram"),
                  ("uc.png", "Рис. 4. UML Use Case Diagram"),
                  ("sq.png", "Рис. 5. UML Sequence Diagram «Забронювати квиток»"),
                  ("st.png", "Рис. 6. UML State Machine Diagram «Бронювання»")]:
    s.append(img(name, maxh=11.5 * cm if name in ("ov.png", "st.png", "co.png") else 22 * cm))
    s.append(Paragraph(cap, C)); s.append(Spacer(1, 10))
SimpleDocTemplate(out, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.6 * cm, bottomMargin=1.5 * cm,
                  title="Архітектурний опис системи бронювання квитків", author="Голуб В.А.").build(s)
print("ok")
