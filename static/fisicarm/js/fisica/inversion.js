import { rango, positivo } from "./base.js";

/** Inversión perfecta desde +M₀. TI ≥ 0 y T1 > 0 en ms. Recuperación completa entre ciclos. */
export function recuperar(ti,t1) {
    return 1-2*Math.exp(-rango(ti,0)/positivo(t1));
}

export function anular(t1) {
    return positivo(t1)*Math.LN2;
}
