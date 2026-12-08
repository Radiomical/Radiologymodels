import { rango, vuelta, gammaHz } from "./base.js";
import { conjunto } from "./fases.js";

/** Campo medio y semianchura en µT, TE en ms. Nueve frecuencias estáticas.
 * La fase central sin envolver y el argumento de la media compleja son medidas distintas. */
export function campoLocal(media,ancho,te) {
    const hz=gammaHz*rango(media,-10,10)*1e-6;
    const paso=gammaHz*rango(ancho,0,10)*1e-6/4;
    const escala=vuelta*rango(te,0)/1000;
    return {...conjunto(hz*escala,paso*escala),hz,grados:hz*te*.36};
}
