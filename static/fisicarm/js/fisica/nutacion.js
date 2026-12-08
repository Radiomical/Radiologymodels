import { rango, gammaHz, vuelta } from "./base.js";

/** B₁ corrotante en µT y duración en ms. Desde +z, giro ideal hacia +x en resonancia.
 * La proyección x conserva signo aunque la magnitud transversal sea siempre positiva. */
export function nutacion(b1,t) {
    const alfa = vuelta*gammaHz*rango(b1,0)*rango(t,0)*1e-9;
    return {grados:alfa*360/vuelta, x:Math.sin(alfa), z:Math.cos(alfa)};
}
