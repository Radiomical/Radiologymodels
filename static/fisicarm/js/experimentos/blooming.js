import { montar, vista, num } from "./panel.js";
import { blooming, lado, radio, pixel } from "../fisica/blooming.js";

function mapa(titulo,datos,limite,pie,umbral){
    const c=document.createElement("canvas");
    c.width=c.height=lado*6;
    c.setAttribute("role","img");
    c.setAttribute("aria-label",titulo);
    const ctx=c.getContext("2d");
    datos.forEach((v,i)=>{
        if(v===null) ctx.fillStyle="#151c27";
        else if(limite){
            // Escala divergente fija. El gris claro representa cero.
            const f=Math.min(1,Math.abs(v)/limite);
            const rgb=(v<0?[27,81,161]:[190,56,19]).map(q=>Math.round(244+(q-244)*f));
            ctx.fillStyle="rgb("+rgb.join(",")+")";
        }else{
            const gris=Math.round(255*v);
            ctx.fillStyle="rgb("+gris+","+gris+","+gris+")";
            if(umbral && v<umbral) ctx.fillStyle="#00867d";
        }
        ctx.fillRect(i%lado*6,Math.floor(i/lado)*6,6,6);
    });
    ctx.strokeStyle="#f2bc44";
    ctx.lineWidth=2;
    ctx.beginPath();
    ctx.arc(c.width/2,c.height/2,radio*6/pixel,0,2*Math.PI);
    ctx.stroke();
    return vista(titulo,c,pie);
}

montar("blooming",{
    controles:{te:["TE","ms",0,50,1,20],b0:["Campo B₀","T",0,1,1,3,{"1.5":"1,5 T","3":"3 T"}],
        chi:["Contraste Δχ","ppm",-1,1,.01,.8],umbral:["Umbral","",.2,.8,.05,.75],
        mascara:["Magnitud","",0,1,1,0,{0:"Escala de grises",1:"Resaltar bajo el umbral"}]},
    acciones:{"TE cero":()=>({te:0}),"TE corto":()=>({te:5}),"TE largo":()=>({te:40}),"Invertir Δχ":p=>({chi:-p.chi})},
    reto:"Compara TE cero y TE largo sin cambiar el umbral. Invierte Δχ. Comprueba qué mapas cambian de signo y si cambia la extensión de la pérdida de señal.",
    modelo:["Corte central de una esfera sin señal, de radio a = 3 mm, con B₀ vertical. En el exterior, ΔB = B₀ Δχ (a/r)³ (3 cos² θ − 1)/3. El ángulo se mide respecto a B₀. Azul indica valores negativos y naranja positivos. El interior se excluye del mapa de campo.",
        "Cada píxel de 0,5 mm promedia 8 × 8 subpíxeles complejos exp(iγ ΔB TE). Se muestran la fase envuelta y la magnitud de la media. El círculo amarillo marca el tamaño real. Las escalas son fijas y el color del campo se satura en ±0,6 µT.",
        "Se cuenta el área bajo el umbral, incluida la fuente. Depende de la discretización, del TE y del umbral. El corte ideal no modela espesor, T2 intrínseco, filtrado SWI ni la respuesta completa de un equipo. No mide el tamaño de una lesión."],
    calcular(p){
        const e=blooming(p), real=Math.PI*radio**2;
        return {datos:[["Sección real",num(real,2)+" mm²"],["Área oscura",num(e.area,2)+" mm²"],["Razón de áreas",num(e.area/real,2)+" ×"]],
            vistas:[mapa("Campo exterior",e.campo,.6,"−0,6 a +0,6 µT"),mapa("Fase",e.fase,Math.PI,"−π a +π rad"),
                mapa("Magnitud",e.magnitud,0,p.mascara?"Verde bajo el umbral":"Negro 0 · blanco 1",p.mascara?p.umbral:0)],
            pista:"Cada píxel oscuro aporta 0,25 mm². El diámetro de la esfera sigue siendo 6 mm en los tres mapas."};
    }
});
