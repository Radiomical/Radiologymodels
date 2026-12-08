// Ejecutar desde webpage con node --test FISICARM/relajacion.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { curvas, magnetizacion } from "../static/fisicarm/js/fisica/relajacion.js";

test("Pulso de 90 grados y valores de referencia en las dos constantes", () => {
    assert.deepEqual(magnetizacion(0, 900, 100), {mz: 0, mxy: 1});
    for (const [t1, t2] of [[900, 100], [200, 200], [3000, 10]]) {
        assert.ok(Math.abs(magnetizacion(t1, t1, t2).mz - 0.6321205588285577) < 1e-12);
        assert.ok(Math.abs(magnetizacion(t2, t1, t2).mxy - 0.36787944117144233) < 1e-12);
        assert.deepEqual(magnetizacion(1e8, t1, t2), {mz: 1, mxy: 0});
    }
});

test("Muestreo creciente, componentes acotadas y evolución monótona", () => {
    for (const fin of [500, 3000]) {
        const puntos = curvas(900, 100, fin);
        assert.equal(puntos[0].t, 0);
        assert.equal(puntos.at(-1).t, fin);
        puntos.slice(1).forEach(({t, mz, mxy}, i) => {
            assert.ok(t > puntos[i].t);
            assert.ok(mz >= puntos[i].mz && mz <= 1);
            assert.ok(mxy <= puntos[i].mxy && mxy >= 0);
        });
    }
});

test("Las constantes actúan sobre componentes independientes", () => {
    const base = magnetizacion(100, 900, 100);
    assert.equal(base.mz, magnetizacion(100, 900, 50).mz);
    assert.equal(base.mxy, magnetizacion(100, 1200, 100).mxy);
});

test("Rechazo de tiempos no físicos y valores no finitos", () => {
    for (const invalido of [0, -1, NaN, Infinity, "100", null]) {
        assert.throws(() => magnetizacion(1, invalido, 100), RangeError);
        assert.throws(() => magnetizacion(1, 900, invalido), RangeError);
        assert.throws(() => curvas(900, 100, invalido), RangeError);
        if (invalido !== 0) assert.throws(() => magnetizacion(invalido, 900, 100), RangeError);
    }
});
