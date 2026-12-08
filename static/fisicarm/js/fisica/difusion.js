import { rango, positivo, gammaHz, vuelta } from "./base.js";

/** Stejskal–Tanner. G en mT/m, duración δ y separación entre inicios Δ en ms.
 * γ angular en rad/s/T. Tras calcular en s/m² se divide entre 10⁶ para obtener s/mm². */
export function valorB(g,d,D) {
    rango(g,0);
    positivo(d);
    rango(D,d);
    return (vuelta*gammaHz*g*1e-3*d*1e-3)**2 * ((D-d/3)*1e-3) / 1e6;
}

/** Atenuación relativa con ADC en mm²/s. Difusión gaussiana y un solo compartimento. */
export function atenuacion(b,adc) {
    return Math.exp(-rango(b,0)*rango(adc,0));
}

/** Inversión de la razón S(b)/S(0). Dos medidas con el mismo b no determinan una pendiente. */
export function estimar(b,razon) {
    rango(b,0);
    rango(razon,0,1);
    return b === 0 || razon === 0 ? null : -Math.log(razon)/b;
}
