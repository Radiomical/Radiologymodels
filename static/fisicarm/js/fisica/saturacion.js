import { rango, positivo } from "./base.js";
import { separacion } from "./fases.js";

/** CHESS esquemático. Banda rectangular en Hz, B₀ en T, espera y T1 en ms.
 * Dentro de banda un pulso de 90° y el spoiler dejan Mz=0. Fuera de banda Mz=M₀. */
export function saturar({b0,centro,ancho,local,espera,t1}) {
    positivo(ancho); positivo(t1); rango(espera,0);
    rango(local,-500,500); rango(centro,-1000,1000);
    const agua=local, grasa=local-separacion(b0);
    const dentro=f=>Math.abs(f-centro)<=ancho/2;
    const recuperada=(f,t)=>dentro(f)?-Math.expm1(-espera/t):1;
    return {agua,grasa,aguaDentro:dentro(agua),grasaDentro:dentro(grasa),
        mzAgua:recuperada(agua,1200),mzGrasa:recuperada(grasa,t1)};
}
