import { gammaHz, rango, positivo, vuelta } from "./base.js";

/** Gradiente rectangular G en mT/m, duración y espera en ms. Posición en mm.
 * Un segundo lóbulo opcional de signo opuesto compensa exactamente el primero.
 * El gradiente cambia la frecuencia instantánea. La fase depende del área ya recorrida. */
export function codificar({g,d,espera,compensar},t,x) {
    rango(g,-40,40);
    positivo(d);
    rango(t,0);
    rango(x,-100,100);
    const segundo = d+rango(espera,0);
    const activo = t<d ? g : compensar && t>=segundo && t<segundo+d ? -g : 0;
    const area = g*(Math.min(t,d)-(compensar ? Math.max(0,Math.min(t-segundo,d)) : 0));
    // mT/m × mm = 10⁻⁶ T. Un ms aporta otro factor 10⁻³ al integrar.
    const frecuencia = gammaHz*activo*x*1e-6;
    const fase = vuelta*gammaHz*area*x*1e-9;
    return {area,frecuencia,fase,activo};
}
