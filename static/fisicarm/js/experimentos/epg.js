import { montar, grafica, dibujo, vista, num, pct } from "./panel.js";
import { epg } from "../fisica/epg.js";

function mapa(tren,indice){
    const s=dibujo(340,222,"Órdenes de coherencia transversal y longitudinal por eco");
    // Una escala raíz común hace visibles las vías débiles sin normalizar cada columna.
    for(const [j,nombre] of ["transversal","longitudinal"].entries()){
        const y=12+j*108;
        s.trazar("text",{x:5,y:y+9},j?"Z":"F+");
        for(let i=0;i<tren.length;i++) for(let k=-8;k<=8;k++){
            const valor=tren[i][nombre][2*tren.length+k];
            s.trazar("rect",{x:38+18*i,y:y+5*(8-k),width:17,height:4.7,
                fill:j?"#7540a5":"#006c68",opacity:.06+.94*Math.sqrt(Math.min(1,valor))});
        }
        s.trazar("text",{x:18,y:y+47},"0");
        s.trazar("rect",{x:38+18*(indice-1),y,width:17,height:85,stroke:"#b9490c",fill:"none"});
        for(const i of [1,4,8,12,16]) s.trazar("text",{x:47+18*(i-1),y:y+100,"text-anchor":"middle"},i);
    }
    return vista("Órdenes +8 a −8 · número de eco",s,"Arriba F+ · abajo Z · orden cero en la fila central");
}
montar("epg",{
    controles:{inicio:["Ángulo inicial","°",40,180,5,120],fin:["Ángulo final","°",40,180,5,160],
        esp:["Espaciado","ms",4,24,1,10],t1:["T1","ms",400,2500,50,1000],t2:["T2","ms",20,250,5,80],i:["Eco observado","",1,16,1,4]},
    animar:"i",acciones:{"Todos a 180°":()=>({inicio:180,fin:180}),"Todos a 90°":()=>({inicio:90,fin:90}),
        "Tren variable":()=>({inicio:70,fin:160})},
    reto:"Compara el tren ideal con el de 90°. Sigue las bandas violetas y cambia T1 manteniendo T2. ¿Por qué cambia la señal de los ecos posteriores?",
    modelo:["Tras una excitación de 90° la magnetización está en +x. Hay 16 refocalizaciones sobre x con ángulos que varían linealmente entre los extremos. Cada semieco desplaza un orden transversal en cada sentido. La relajación actúa durante ambos semiecos.",
        "El modelo EPG conserva los órdenes de −32 a +32. La señal es |F₀⁺|. Con pulsos de 180° sigue exp(−TE/T2). Con otros ángulos, parte de la coherencia pasa a Z y puede regresar a F⁺ en pulsos posteriores.",
        "El mapa muestra solo los órdenes centrales con intensidad proporcional a la raíz del módulo. Z almacenada es la norma de los órdenes Z distintos de cero. No equivale por sí sola a la amplitud de un eco estimulado.",
        "Sin difusión, perfiles de corte, gradientes de imagen ni imperfecciones adicionales. El indicador de ángulo corresponde al pulso que precede al eco seleccionado."],
    calcular(p){
        const tren=epg(p), e=tren[p.i-1];
        const pts=k=>tren.map((v,i)=>[i+1,v[k]]);
        return {datos:[["Eco EPG",pct(e.eco)],["Z almacenada",num(e.almacenada,3)],["Ángulo",num(e.angulo)+"°"]],
            vistas:[grafica("Señal relativa · número de eco",[0,16],[0,1],[["EPG",pts("eco")],["180°",pts("ideal")]],p.i),mapa(tren,p.i)],
            pista:"Eco "+p.i+" a "+p.i*p.esp+" ms · referencia ideal "+pct(e.ideal)+". La columna naranja indica los estados en ese instante."};
    }
});
