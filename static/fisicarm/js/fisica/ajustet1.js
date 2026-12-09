import { ajustar } from "./ajuste.js";
import { positivo, rango } from "./base.js";

/** Inversión ideal desde el equilibrio. Mz/M₀ = 1 − 2 exp(−TI/T1). Se comparan los seis TI del capítulo. La magnitud elimina la información del signo. Se presupone recuperación completa antes de cada inversión. Tiempos positivos en ms. */
export function ajuste(p) {
    positivo(p.real);
    rango(p.candidato,200,3000);
    return ajustar((t,tau)=>1-2*Math.exp(-t/tau),[100,300,600,900,1500,3000],p,200,3000,10);
}
