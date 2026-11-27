# Завдання 2. Шари системи та UML Component Diagram

Файл діаграми: [component_diagram.pdf](component_diagram.pdf)

## Шари
| Шар | Компоненти | Роль |
|---|---|---|
| **Presentation** (UI / клієнт) | WebClient (SPA), MobileApp, REST API Controllers | Показує афішу та схему залу, приймає дії користувача, валідує формат запитів, перетворює JSON ↔ DTO. Бізнес-логіки тут немає. |
| **Business Logic** (сервіси, правила) | EventService, BookingService, PaymentService, NotificationService | Реалізує правила: не більше 10 місць в одному бронюванні, резерв на 15 хв, розрахунок суми з урахуванням категорії місця, переходи станів бронювання, надсилання e-квитків. |
| **Data Access** (робота з даними) | EventRepository, BookingRepository, PaymentGatewayAdapter | Інкапсулює SQL-запити й транзакції PostgreSQL та виклики API платіжного шлюзу. Надає верхньому шару інтерфейси репозиторіїв. |

## Взаємодія між шарами
1. Клієнт викликає REST-ендпоінт (`POST /bookings`). Контролер Presentation-шару викликає `BookingService` — лише через інтерфейс сервісу (залежність `«use»`).
2. `BookingService` перевіряє правила, звертається до `EventService` (вільні місця) і до `BookingRepository` (збереження), а після оплати — до `NotificationService`.
3. Data Access виконує SQL у PostgreSQL або HTTPS-запит до платіжного шлюзу й повертає доменні об'єкти.

Усі залежності спрямовані **згори вниз** (Presentation → Business → Data), тому нижні шари нічого не знають про верхні.
Завдяки цьому можна замінити UI або БД, не змінюючи бізнес-логіку.
