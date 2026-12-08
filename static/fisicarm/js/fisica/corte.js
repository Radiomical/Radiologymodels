import { gammaHz, rango, positivo } from "./base.js";

/** Perfil rectangular ideal. Gradiente con signo en mT/m, banda y desplazamiento en Hz.
 * La pendiente numérica en Hz/mm incluye los factores de mT y mm. */
export function corte(g,banda,offset) {
    rango(g,-40,40);
    positivo(banda);
    rango(offset,-20000,20000);
    if (!g) throw new RangeError("Sin gradiente no hay selección espacial");
    const pendiente = gammaHz*g*1e-6;
    const centro = offset/pendiente, grosor = banda/Math.abs(pendiente);
    return {pendiente,centro,grosor,min:centro-grosor/2,max:centro+grosor/2};
}
