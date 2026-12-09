import test from "node:test";
import assert from "node:assert/strict";
import { estadoEco } from "../static/fisicarm/js/fisica/eco.js";

function cerca(a, b) {
    assert.ok(Math.abs(a - b) < 1e-12, a + " difiere de " + b);
}

test("Tras 90° los nueve grupos parten alineados y con señal unidad", () => {
    const inicio = estadoEco(0, 80, 100, 8);
    assert.equal(inicio.vectores.length, 9);
    for (const v of inicio.vectores) {
        cerca(v.x, 1);
        cerca(v.y, 0);
    }
    cerca(inicio.eco, 1);
    cerca(inicio.libre, 1);
});

test("El giro sobre x refleja cada fase sin cambiar el módulo ni la velocidad de giro", () => {
    const antes = estadoEco(40, 80, 100, 8, true);
    const despues = estadoEco(40, 80, 100, 8);
    cerca(antes.eco, despues.eco);
    antes.vectores.forEach(({x, y}, i) => {
        cerca(x, despues.vectores[i].x);
        cerca(-y, despues.vectores[i].y);
        cerca(y, Math.exp(-0.4) * Math.sin(2 * Math.PI * (i - 4) * 2 * 0.04));
    });
    const rapido = estadoEco(50, 80, 100, 8).vectores[8];
    cerca(Math.atan2(rapido.y, rapido.x), -2 * Math.PI * 8 * 0.03);
});

test("En TE se recupera la coherencia y se conserva la pérdida por T2", () => {
    for (const te of [20, 80, 160]) for (const t2 of [30, 100, 200]) {
        for (const df of [0, 8, 20]) {
            const e = estadoEco(te, te, t2, df);
            cerca(e.eco, Math.exp(-te / t2));
            for (const v of e.vectores) cerca(v.y, 0);
        }
    }
    // La suma de nueve fasores equiespaciados admite esta comprobación independiente.
    const paso = Math.PI * 2 * 0.08;
    cerca(estadoEco(80, 80, 100, 8).libre, Math.exp(-0.8) * Math.abs(Math.sin(9 * paso) / (9 * Math.sin(paso))));
});

test("Sin dispersión ambas curvas siguen T2. Con dispersión están acotadas por T2", () => {
    for (let t = 0; t <= 100; t++) {
        const limite = Math.exp(-t / 100);
        const uniforme = estadoEco(t, 80, 100, 0);
        cerca(uniforme.eco, limite);
        cerca(uniforme.libre, limite);
        const e = estadoEco(t, 80, 100, 8);
        if (t <= 40) cerca(e.eco, e.libre);
        for (const valor of [e.eco, e.libre]) assert.ok(valor >= 0 && valor <= limite + 1e-12);
    }
});

test("Nueve fases equiespaciadas se anulan antes del pulso y se reúnen en TE", () => {
    // A los 40 ms, Δf = 1/(9·0,040 s) da 2π/9 entre grupos consecutivos.
    // La semiamplitud del modelo abarca cuatro intervalos de frecuencia en Hz.
    const df = 4 / (9 * 0.040);
    cerca(estadoEco(40, 80, 100, df, true).eco, 0);
    cerca(estadoEco(80, 80, 100, df).libre, 0);
    cerca(estadoEco(80, 80, 100, df).eco, Math.exp(-0.8));
});

test("Se rechazan duraciones inválidas, tiempos negativos y valores no finitos", () => {
    for (const args of [[-1,80,100,8], [0,0,100,8], [0,80,-1,8], [0,80,100,-1],
        [0,80,NaN,8], [Infinity,80,100,8], [0,"80",100,8]]) {
        assert.throws(() => estadoEco(...args), RangeError);
    }
});
