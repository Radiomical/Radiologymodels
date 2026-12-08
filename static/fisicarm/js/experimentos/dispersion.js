import { montar, abanico, grafica, serie, num, pct } from "./panel.js";
import { desplazamientos } from "../fisica/dispersion.js";

montar("dispersion",{
    controles:{g:["Gradiente","mT/m",0,60,1,40],d:["Duración por lóbulo","ms",1,30,1,20],
        media:["Desplazamiento medio","µm",-20,20,.1,3],paso:["Paso entre grupos","µm",0,10,.0001,2]},
    acciones:{"Movimiento común":()=>({media:5,paso:0}),"Fases uniformes":()=>({g:40,d:20,paso:1/(9*42.58*.0008)}),
        "Sin gradiente":()=>({g:0})},
    reto:"Aplica movimiento común y cambia el desplazamiento medio. Después distribuye las fases uniformemente. ¿Qué ocurre si anulas el gradiente?",
    modelo:["Nueve grupos se desplazan entre dos lóbulos efectivos de áreas opuestas. Los desplazamientos son media + j · paso, con j entre −4 y 4. La posición permanece fija durante cada lóbulo.",
        "Fase residual = γ G δ Δx en unidades SI. Se toma positivo el segundo lóbulo. Una traslación común rota la señal. Un paso de 40° reparte nueve vectores alrededor de una circunferencia y anula su media.",
        "Se omiten relajación y movimiento durante los pulsos. Es una distribución discreta de desplazamientos elegidos, sin estimación de ADC ni modelo de movimiento browniano. Con señal prácticamente nula se oculta la fase."],
    calcular(p){
        const f=paso=>desplazamientos(p.g,p.d,p.media,paso),e=f(p.paso);
        return {datos:[["Magnitud",pct(e.magnitud)],["Fase de la media",e.magnitud<.0001?"Indefinida":num(e.fase)+"°"],
            ["Paso angular",num(e.radPorMicra*p.paso*180/Math.PI)+"°"]],
            vistas:[abanico(e),grafica("Magnitud · paso (µm)",[0,10],[0,1],[["Media vectorial",serie(10,t=>f(t).magnitud,240)]],p.paso)],
            pista:"Desplazamientos entre "+num(p.media-4*p.paso,2)+" y "+num(p.media+4*p.paso,2)+" µm. La fase común cambia la orientación de todas las flechas por igual."};
    }
});
