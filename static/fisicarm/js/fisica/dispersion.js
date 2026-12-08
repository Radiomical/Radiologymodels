import { rango, gammaHz, vuelta } from "./base.js";
import { conjunto } from "./fases.js";

/** Dos lóbulos efectivos de igual área y signo opuesto. Posición constante en cada uno.
 * G en mT/m, duración en ms, desplazamientos en µm. Fase definida para el segundo lóbulo positivo. */
export function desplazamientos(g,d,media,paso) {
    rango(media,-100,100); rango(paso,0,100);
    const radPorMicra=vuelta*gammaHz*rango(g,0,100)*rango(d,0,100)*1e-12;
    return {...conjunto(radPorMicra*media,radPorMicra*paso),radPorMicra};
}
