# Diagrama de Casos de Uso (UML) — Reservas de Hotel

> **Aclaración técnica:** Mermaid **no** tiene un tipo nativo de diagrama de casos de uso
> UML. Se emula con un `flowchart`: los **actores** a los costados y los **casos de uso**
> como óvalos dentro del límite del sistema. Es el complemento visual del documento
> textual `casos.md` (donde están los flujos paso a paso). Actores y casos de uso son los
> mismos definidos allí.

```mermaid
flowchart LR
    Admin["Administrador"]
    Recep["Recepcionista"]

    subgraph Sistema["Sistema de Reservas"]
        direction TB
        CU01(["CU-01 · Registrar ciudad"])
        CU02(["CU-02 · Registrar hotel en ciudad"])
        CU03(["CU-03 · Mover hotel de ciudad"])
        CU04(["CU-04 · Crear habitación en hotel"])
        CU05(["CU-05 · Registrar empleado con legajo"])
        CU06(["CU-06 · Asignar empleado a hotel"])
        CU07(["CU-07 · Registrar cliente"])
        CU08(["CU-08 · Asignar pasaporte a cliente"])
        CU09(["CU-09 · Crear y activar una reserva"])
    end

    Admin --- CU01
    Admin --- CU02
    Admin --- CU03
    Admin --- CU04
    Admin --- CU05
    Admin --- CU06

    Recep --- CU07
    Recep --- CU08
    Recep --- CU09
```

## Dependencias entre casos de uso (precondiciones)

Algunos casos requieren que otro se haya ejecutado antes (precondiciones declaradas en
`casos.md`). Se modelan como relaciones `«include»` aproximadas:

```mermaid
flowchart TB
    CU01(["CU-01 Registrar ciudad"])
    CU02(["CU-02 Registrar hotel en ciudad"])
    CU04(["CU-04 Crear habitación"])
    CU05(["CU-05 Registrar empleado con legajo"])
    CU06(["CU-06 Asignar empleado a hotel"])
    CU07(["CU-07 Registrar cliente"])
    CU09(["CU-09 Crear y activar reserva"])

    CU02 -. requiere .-> CU01
    CU04 -. requiere .-> CU02
    CU06 -. requiere .-> CU02
    CU06 -. requiere .-> CU05
    CU09 -. requiere .-> CU04
    CU09 -. requiere .-> CU07
```

> Las dependencias salen de las **precondiciones** de cada caso de uso en `casos.md`
> (p. ej. CU-09 "Crear y activar una reserva" requiere que existan el cliente —CU-07— y
> la habitación —CU-04—).
