import { montar, abanico, grafica, serie, num, pct } from "./panel.js";
import { campoLocal } from "../fisica/campo.js";

montar("campo",{
    controles:{media:["Campo medio ΔB","µT",-2,2,.01,1],ancho:["Semianchura","µT",0,1,.01,.3],
        te:["TE","ms",0,60,.1,20]},animar:"te",
    acciones:{"Campo uniforme":()=>({ancho:0}),"Dispersión sin sesgo":()=>({media:0,ancho:.5}),
        "Invertir campo medio":p=>({media:-p.media})},
    reto:"En campo uniforme aumenta TE y compara la fase acumulada con la fase visible. Añade dispersión con media cero y observa la magnitud.",
    modelo:["Se distribuyen nueve grupos de igual peso entre ΔB medio menos y más la semianchura. Δf = 42,58 Hz por µT × ΔB. Para cada grupo φ = 360° · Δf · TE/1000 con TE en ms.",
        "La señal se obtiene promediando los vectores complejos. Su fase se muestra entre −180° y +180°. Cuando la media pasa por cero, la fase pierde significado y puede saltar 180°. La fase central acumulada se muestra sin envolver.",
        "Sin relajación ni pulso de refocalización. Las frecuencias discretas permiten realineamientos. La fase depende del convenio de signo. Esta actividad no reconstruye susceptibilidad ni simula QSM."],
    calcular(p){
        const f=t=>campoLocal(p.media,p.ancho,t),e=f(p.te);
        return {datos:[["Magnitud",pct(e.magnitud)],["Fase visible",e.magnitud<.0001?"Indefinida":num(e.fase)+"°"],
            ["Fase central",num(e.grados)+"°"]],
            vistas:[abanico(e),grafica("Magnitud · TE (ms)",[0,60],[0,1],[["Con dispersión",serie(60,t=>f(t).magnitud,300)],["Uniforme",[[0,1],[60,1]]]],p.te)],
            pista:"Desplazamiento medio "+num(e.hz,2)+" Hz. El campo abarca de "+num(p.media-p.ancho,2)+" a "+num(p.media+p.ancho,2)+" µT."};
    }
});
