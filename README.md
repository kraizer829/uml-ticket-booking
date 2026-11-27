# Опис архітектури за допомогою UML-діаграм: система бронювання квитків

Практичне завдання з дисципліни «Архітектура та проєктування програмного забезпечення».
Виконав: **Голуб Владислав Анатолійович**, група КН-4, НТУ.

Пояснення до кожного завдання наведено в `README.md` відповідної папки, а діаграми збережено у PDF.

| Завдання | Зміст | Папка |
|---|---|---|
| 1 | Опис предметної області, Class Diagram, архітектурний підхід | [task1-class-diagram](task1-class-diagram) |
| 2 | Шари Presentation / Business Logic / Data Access, Component Diagram | [task2-component-diagram](task2-component-diagram) |
| 3 | Use Case Diagram + Sequence Diagram для функції «Забронювати квиток» | [task3-use-case-sequence](task3-use-case-sequence) |
| 4 | State Machine Diagram для об'єкта «Бронювання» | [task4-state-machine](task4-state-machine) |
| 5 | Архітектурний опис системи (PDF) | [task5-architecture-description](task5-architecture-description) |

Вихідні коди діаграм (Graphviz `.dot`, Python) лежать у [`src/`](src).
```bash
cd src
dot -Tpdf class.dot -o ../task1-class-diagram/class_diagram.pdf
dot -Tpdf overview.dot -o ../task1-class-diagram/architecture_overview.pdf
dot -Tpdf component.dot -o ../task2-component-diagram/component_diagram.pdf
dot -Tpdf state.dot -o ../task4-state-machine/state_machine_diagram.pdf
python3 plot.py   # use case + sequence
```
