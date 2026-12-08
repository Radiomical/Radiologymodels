import { montar, dibujo, vista, grafica, serie, num, pct } from "./panel.js";
import { tensor } from "../fisica/tensor.js";

function elipsoide(p,e){
    const s=dibujo(300,224,"Sección meridiana del elipsoide con gradiente y dirección perpendicular");
    const escala=88/Math.sqrt(2.5);
    s.trazar("ellipse",{cx:150,cy:110,rx:escala*Math.sqrt(p.a),ry:escala*Math.sqrt(p.r),
        fill:"#d5f0ec",stroke:"#006c68","stroke-width":2});
    s.trazar("line",{x1:42,y1:110,x2:258,y2:110,class:"pr-eje"});
    s.trazar("line",{x1:150,y1:10,x2:150,y2:210,class:"pr-eje"});
    s.trazar("text",{x:262,y:115},"∥");
    s.trazar("text",{x:160,y:16},"⊥");
    s.trazar("path",{d:"M0 0 H98 l-10 -5 M98 0 l-10 5",transform:"translate(150 110) rotate("+(-p.angulo)+")",
        stroke:"#7540a5","stroke-width":3,fill:"none"});
    s.trazar("circle",{cx:150,cy:110,r:4,color:"#102840"});
    return vista("Sección del elipsoide",s,"Gradiente violeta · ejes proporcionales a √λ · FA "+num(e.fa,3));
}

montar("tensor",{
    controles:{a:["Difusión paralela","µm²/ms",.1,2.5,.05,1.7],r:["Difusión transversal","µm²/ms",.1,2.5,.05,.4],
        b:["Valor b","s/mm²",0,2500,50,1000],angulo:["Dirección","°",0,180,1,30]},
    animar:"angulo",acciones:{"Paralelo":()=>({angulo:0}),"Perpendicular":()=>({angulo:90}),"Isotrópico":()=>({a:.8,r:.8})},
    reto:"Compara las direcciones paralela y perpendicular. Cambia al tensor isotrópico y reproduce la rotación. ¿Qué ocurre si b vale cero?",
    modelo:["Tensor 3D de revolución con dos autovalores transversales iguales. Se muestra una sección que contiene el eje de simetría y el gradiente. Los semiejes son proporcionales a la raíz de la difusividad. La flecha indica orientación y tiene longitud fija.",
        "ADC(g) = gᵀDg = λ∥ cos² θ + λ⊥ sen² θ. La señal relativa es exp(−b · ADC) tras convertir µm²/ms a mm²/s. La difusividad media MD es (λ∥ + 2λ⊥)/3. La anisotropía fraccional FA es cero para una esfera.",
        "Se introduce un tensor conocido. No se ajusta a datos clínicos ni se modelan fibras cruzadas. Un gradiente y su opuesto dan la misma atenuación."],
    calcular(p){
        const f=t=>tensor(p.a,p.r,p.b,t), e=f(p.angulo);
        return {datos:[["ADC (µm²/ms)",num(e.adc,3)],["Señal S/S₀",pct(e.senal)],["MD (µm²/ms)",num(e.md,3)]],
            vistas:[elipsoide(p,e),grafica("Señal · ángulo (°)",[0,180],[0,1],[["S/S₀",serie(180,t=>f(t).senal,180)]],p.angulo)],
            pista:"Señal paralela "+pct(f(0).senal)+" · perpendicular "+pct(f(90).senal)+". "+
                (p.a===p.r?"La difusión es igual en todas las direcciones.":p.b===0?"Sin ponderación de difusión, la señal permanece en S₀.":"A mayor ADC direccional, menor señal para este b.")};
    }
});
