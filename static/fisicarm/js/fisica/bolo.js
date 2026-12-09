import { positivo, rango } from "./base.js";

/** Primer paso gamma-variante de altura unidad en el pico. Tiempos en s, sin recirculación. */
export function bolo(t,llegada,pico) {
    const x=(rango(t,0)-rango(llegada,0))/positivo(pico);
    return x<=0 ? 0 : x**3*Math.exp(3*(1-x));
}
