import { ajustar } from "./ajuste.js";
import { positivo, rango } from "./base.js";

/** Modelo monoexponencial de eco de espín S/S₀ = exp(−TE/T2). Se conocen S₀ y los once TE. Se excluyen ecos estimulados, mezcla de tejidos y errores de refocalización. Tiempos positivos en ms. */
export function ajuste(p) {
    positivo(p.real);
    rango(p.candidato,10,250);
    return ajustar((t,tau)=>Math.exp(-t/tau),[10,20,30,40,60,80,100,120,160,200,240],p,10,250,1);
}
