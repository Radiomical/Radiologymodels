import { montar, grafica, serie, dibujo, vista, pct, num } from "./panel.js";
import { mezcla, espectros } from "../fisica/parcial.js";

function mapa(p){
    const s=dibujo(320,210,"Vóxel rectangular sobre dos regiones");
    for(const [x,color,txt] of [[10,"#e4d7f4","A"],[160,"#f9dfcb","B"]]){
        s.trazar("rect",{x,y:22,width:150,height:150,fill:color});
        s.trazar("text",{x:x+75,y:45,"text-anchor":"middle"},txt);
    }
    s.trazar("rect",{x:160+3*(p.centro-p.ancho/2),y:58,width:3*p.ancho,height:85,
        stroke:"#006c68","stroke-width":3,fill:"white","fill-opacity":.35});
    for(const x of [-40,-20,0,20,40]) s.trazar("text",{x:160+3*x,y:193,"text-anchor":"middle"},x);
    return vista("Posición del vóxel (mm)",s,"El borde verde delimita el volumen observado");
}
montar("parcial",{
    controles:{centro:["Centro","mm",-30,30,.5,-4],ancho:["Anchura del vóxel","mm",5,40,1,20],
        linea:["Anchura espectral","Hz",3,30,1,9]},animar:"centro",
    acciones:{"Solo A":()=>({centro:-25}),"Mitad y mitad":()=>({centro:0}),"Solo B":()=>({centro:25})},
    reto:"Coloca el centro a −4 mm y ensancha el vóxel. ¿Qué pico crece aunque el centro siga dentro de A?",
    modelo:["La fracción A es la longitud del vóxel a la izquierda de la frontera dividida por su anchura. Se supone una sección constante y un perfil de selección rectangular.",
        "Cada región aporta dos líneas de absorción lorentzianas en −35 y +30 Hz con amplitudes distintas. Se suman espectros en fase ponderados por las fracciones geométricas. No se asignan metabolitos reales.",
        "El ejemplo aísla el volumen parcial geométrico. No simula la respuesta espacial de MRSI, la contaminación por lóbulos laterales ni la cuantificación de concentraciones."],
    calcular(p){
        const e=mezcla(p.centro,p.ancho), f=x=>espectros(x,p.linea,e.a);
        return {datos:[["Fracción A",pct(e.a)],["Fracción B",pct(e.b)],["Centro",num(p.centro)+" mm"]],
            vistas:[mapa(p),grafica("Señal relativa · frecuencia (Hz)",[-100,100],[0,1.2],
                [["Mezcla",serie(100,x=>f(x).total,400,-100)],["A",serie(100,x=>f(x).a,400,-100)],["B",serie(100,x=>f(x).b,400,-100)]])],
            pista:"Señal en −35 Hz "+num(f(-35).total,3)+" · señal en +30 Hz "+num(f(30).total,3)+". Cada contribución ya incluye su peso."};
    }
});
