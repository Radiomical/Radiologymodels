import { montar, dibujo, vista, grafica, num } from "./panel.js";
import { corte } from "../fisica/corte.js";

montar("corte", {
    controles:{g:["Intensidad |Gz|","mT/m",5,30,.5,10],signo:["Polaridad","",0,1,1,0,{0:"Positiva",1:"Negativa"}],
        banda:["Banda de RF","Hz",500,6000,50,2000],offset:["Centro de RF","Hz",-9000,9000,100,3000]},
    acciones:{"Centrar":()=>({offset:0}),"Banda de 2 kHz":()=>({banda:2000}),
        "Banda de 4 kHz":()=>({banda:4000}),"Invertir Gz":p=>({signo:1-p.signo})},
    reto:"Compara 2 y 4 kHz sin cambiar el gradiente. Desplaza la RF e invierte Gz. Observa qué le ocurre al centro y qué le ocurre al espesor.",
    modelo:[
        "La frecuencia relativa es Δf = (γ/2π) Gz · z. Con Gz en mT/m y z en mm, la pendiente es 42,58 · Gz Hz/mm. El centro es el desplazamiento de RF dividido por la pendiente con signo.",
        "El espesor es la banda total de RF dividida por el valor absoluto de la pendiente. Se supone una banda rectangular, un gradiente uniforme no nulo y ausencia de desplazamiento químico o inhomogeneidades. El esquema representa una posición ideal."
    ],
    calcular(p) {
        const e = corte(p.signo ? -p.g : p.g,p.banda,p.offset);
        const s = dibujo(300,212,"Región seleccionada en el eje z");
        const y = z=>102-z*1.5;
        s.trazar("rect",{x:88,y:12,width:124,height:180,rx:25,fill:"#deebf3"});
        for (const z of [-60,-30,0,30,60]) {
            s.trazar("line",{x1:62,x2:226,y1:y(z),y2:y(z),class:"pr-eje"});
            s.trazar("text",{x:54,y:y(z)+4,"text-anchor":"end"},z);
        }
        s.trazar("rect",{x:78,y:y(e.max),width:144,height:e.grosor*1.5,fill:"#00726d"});
        s.trazar("text",{x:234,y:y(e.centro)+4},num(e.centro));
        const lim = Math.ceil(60*Math.abs(e.pendiente)/1000);
        const banda = f=>[[-60,f/1000],[60,f/1000]];
        return {datos:[["Centro",num(e.centro,2)+" mm"],["Espesor",num(e.grosor,2)+" mm"],["Pendiente",num(e.pendiente,2)+" Hz/mm"]],
            vistas:[grafica("Frecuencia (kHz) · z (mm)",[-60,60],[-lim,lim],
                [["Δf", [[-60,-.06*e.pendiente],[60,.06*e.pendiente]]],["RF inferior",banda(p.offset-p.banda/2)],["RF superior",banda(p.offset+p.banda/2)]],e.centro),
                vista("Corte sobre el eje z (mm)",s,"El área verde indica la banda excitada")],
            pista:"Se excita desde "+num(e.min,2)+" hasta "+num(e.max,2)+" mm. Las intersecciones con los dos límites de RF fijan los bordes."};
    }
});
