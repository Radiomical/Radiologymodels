import { panelAjuste } from "./ajuste.js";
import { ajuste } from "../fisica/ajustet1.js";

panelAjuste("ajustet1",ajuste,{
    nombre:"T1",eje:"TI",fin:3200,dominio:[200,3000,10],real:1000,candidato:1500,
    modelo:"Inversión ideal desde el equilibrio. Mz/M₀ = 1 − 2 exp(−TI/T1). Se comparan los seis TI del capítulo. La magnitud elimina la información del signo. Se presupone recuperación completa antes de cada inversión."
});
