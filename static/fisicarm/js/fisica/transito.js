import { positivo, rango } from "./base.js";

/** CBF en ml/100 g/min y CBV en ml/100 g. MTT y observación en segundos. */
export function transito(flujo,volumen,t) {
    const mtt=60*positivo(volumen)/positivo(flujo);
    return {mtt,pasado:flujo*rango(t,0)/60,fraccion:Math.exp(-t/mtt)};
}
