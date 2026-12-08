import { rango, positivo } from "./base.js";

/** Eco de espín simplificado. Tiempos en ms, densidad relativa entre 0 y 1.
 * El modelo separa recuperación T1 y decaimiento T2. Se exige 0 ≤ TE < TR. */
export function senal(tr,te,t1,t2,rho) {
    if (rango(te,0) >= positivo(tr)) throw new RangeError("TE debe ser inferior a TR");
    return rango(rho,0,1) * -Math.expm1(-tr/positivo(t1))*Math.exp(-te/positivo(t2));
}
