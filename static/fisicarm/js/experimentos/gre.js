import { montar, grafica, serie, num, pct } from "./panel.js";
import { gradienteEco } from "../fisica/gre.js";

montar("gre",{
    controles:{previo:["Intensidad previa","mT/m",1,20,1,10],d:["Duración previa","ms",1,4,.5,2],
        g:["Lectura","mT/m",1,20,1,10],dur:["Duración de lectura","ms",2,8,.5,4],
        df:["Frecuencia estática Δf","Hz",-150,150,5,50],t:["Instante","ms",0,6,.001,4]},
    limites:p=>({t:p.d+p.dur}),animar:"t",
    acciones:{"Buscar el eco":p=>({t:gradienteEco(p,0).te??p.d+p.dur}),
        "Eco centrado":()=>({previo:10,d:2,g:10,dur:4,t:4}),"Área insuficiente":()=>({previo:15,d:3,g:5,dur:4,t:7})},
    reto:"Centra el eco y cambia Δf. Comprueba qué ocurre con la fase de la señal en k = 0. Después intenta buscar el eco con un área de lectura insuficiente.",
    modelo:["Tras la excitación, el lóbulo negativo de amplitud A y duración d introduce área −A·d. El gradiente de lectura G la compensa en t = d + A·d/G si la lectura dura lo suficiente.",
        "k = (γ/2π) ∫G dt en ciclos/m. En cada posición x, la fase es 2π(kx + Δf·t) con x en metros y t en segundos. Nueve posiciones entre −1 y +1 mm comparten el mismo desplazamiento de frecuencia.",
        "La magnitud es el módulo de la media compleja. Un campo uniforme cambia la fase común. No se aplica un pulso de 180° ni se compensa la dispersión de frecuencias estáticas. El muestreo discreto puede producir lóbulos secundarios. El botón aproxima el cruce al microsegundo."],
    calcular(p){
        const fin=p.d+p.dur, f=t=>gradienteEco(p,Math.min(fin,t)), e=f(p.t);
        const lim=Math.ceil(Math.max(Math.abs(f(p.d).k),Math.abs(f(fin).k))/100)*100;
        const senales=serie(fin,t=>f(t).magnitud,400);
        if(e.te!==null) {senales.push([e.te,1]);senales.sort((a,b)=>a[0]-b[0]);}
        return {datos:[["Cruce de k = 0",e.te===null?"Fuera de lectura":num(e.te,3)+" ms"],
            ["k (ciclos/m)",num(e.k,2)],["Magnitud",pct(e.magnitud)]],
            vistas:[grafica("k (ciclos/m) · tiempo (ms)",[0,fin],[-lim,lim],[["Trayectoria",[[0,0],[p.d,f(p.d).k],[fin,f(fin).k]]]],p.t),
                grafica("Señal relativa · tiempo (ms)",[0,fin],[0,1],[["Magnitud",senales]],p.t)],
            pista:"Área residual "+num(e.area,3)+" (mT/m)·ms. Fase común acumulada por Δf "+num(360*p.df*p.t/1000)+"°. "+
                (e.te===null?"La lectura termina antes del refase.":"En el cruce quedan "+num(360*p.df*e.te/1000)+"° por el campo estático.")};
    }
});
