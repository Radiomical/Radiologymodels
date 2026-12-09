import { panelAjuste } from "./ajuste.js";
import { ajuste } from "../fisica/ajustet2.js";

panelAjuste("ajustet2",ajuste,{
    nombre:"T2",eje:"TE",fin:240,dominio:[10,250,1],real:80,candidato:125,
    modelo:"Modelo monoexponencial de eco de espín S/S₀ = exp(−TE/T2). Se conocen S₀ y los once TE. Se excluyen ecos estimulados, mezcla de tejidos y errores de refocalización."
});
