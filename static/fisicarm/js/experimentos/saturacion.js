import { montar, grafica, serie, num, pct } from "./panel.js";
import { saturar } from "../fisica/saturacion.js";

montar("saturacion",{
    controles:{b0:["B₀","T",0,1,1,1.5,{"1.5":"1,5 T","3":"3 T"}],
        centro:["Centro de banda","Hz",-650,200,.1,-223.5],ancho:["Anchura total","Hz",30,600,5,120],
        local:["Desplazamiento local","Hz",-150,150,1,0],espera:["Espera","ms",0,600,1,40],t1:["T1 de grasa","ms",150,600,10,300]},
    acciones:{"Centrar en grasa":p=>({centro:saturar(p).grasa}),"Desplazar picos":()=>({local:120}),
        "Saturar ambos":p=>({centro:(saturar(p).grasa+p.local)/2,ancho:600})},
    reto:"Desplaza los picos sin mover la banda. Vuelve a centrarla en grasa y aumenta la espera. Observa qué componente reaparece.",
    modelo:["Modelo CHESS ideal de dos picos separados 3,5 ppm. El agua se sitúa en el desplazamiento local y la grasa a menor frecuencia. El perfil rectangular es un esquema de selección. Las líneas verticales representan picos unitarios.",
        "En la banda, un giro perfecto de 90° y la destrucción de coherencia dejan Mz en cero. Durante la espera, Mz/M₀ = 1 − exp(−t/T1). El agua tiene un T1 sintético de 1200 ms. Fuera de la banda se conserva el equilibrio.",
        "No se incluyen perfiles reales de RF, múltiples picos lipídicos, variaciones de B₁ ni los pulsos de inversión de SPIR o SPAIR."],
    calcular(p){
        const e=saturar(p), a=p.centro-p.ancho/2,b=p.centro+p.ancho/2;
        const pico=f=>[[f,0],[f,1]];
        return {datos:[["Agua restante",pct(e.mzAgua)],["Grasa restante",pct(e.mzGrasa)],["Separación",num(e.agua-e.grasa)+" Hz"]],
            vistas:[grafica("Perfil ideal · frecuencia (Hz)",[-1000,600],[0,1],[["Agua",pico(e.agua)],["Grasa",pico(e.grasa)],["Banda",[[a,0],[a,.8],[b,.8],[b,0]]]]),
                grafica("Mz/M₀ · espera (ms)",[0,600],[0,1],[["Agua",serie(600,t=>saturar({...p,espera:t}).mzAgua)],["Grasa",serie(600,t=>saturar({...p,espera:t}).mzGrasa)]],p.espera)],
            pista:"Agua a "+num(e.agua)+" Hz "+(e.aguaDentro?"dentro":"fuera")+" de banda. Grasa a "+num(e.grasa)+" Hz "+(e.grasaDentro?"dentro":"fuera")+" de banda."};
    }
});
