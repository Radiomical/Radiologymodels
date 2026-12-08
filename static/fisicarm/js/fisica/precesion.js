import { gammaHz, rango, positivo, vuelta } from "./base.js";

/** Frecuencia protónica en MHz para B₀ en T. Vector transversal unitario inicial en +x.
 * Tiempo en ns. Convenio gráfico de fase positiva antihoraria en ambos sistemas. */
export function precesion(b0,referencia,t) {
    const f = gammaHz*positivo(b0)/1e6;
    const diferencia = f-rango(referencia,0);
    const fase = frecuencia => vuelta*frecuencia*rango(t,0)/1000;
    return {f,diferencia,lab:fase(f),rel:fase(diferencia)};
}
