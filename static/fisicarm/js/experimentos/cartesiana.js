import { montar, dibujo, vista, num, pct } from "./panel.js";
import { adquirir } from "../fisica/cartesiana.js";

function progreso(titulo,n,leidas,eje) {
    const s=dibujo(320,192,titulo);
    const alto=148/n;
    s.trazar("rect",{x:36,y:10,width:250,height:148,fill:"#e4edf5"});
    s.trazar("rect",{x:36,y:10,width:250,height:alto*leidas,fill:"#00726d"});
    // Un único trazado evita recrear cientos de nodos en cada fotograma.
    const lineas=Array.from({length:n-1},(_,i)=>"M36 "+(10+(i+1)*alto)+"h250");
    s.trazar("path",{d:lineas.join(" "),stroke:"white","stroke-width":Math.min(.5,alto/4)});
    s.trazar("path",{d:"M30 "+(10+leidas*alto)+"h262",stroke:"#b9490c","stroke-width":2});
    s.trazar("text",{x:160,y:181,"text-anchor":"middle"},eje);
    return vista(titulo,s,num(leidas,2)+" de "+n);
}
montar("cartesiana",{
    controles:{volumen:["Adquisición","",0,1,1,1,{0:"Un corte 2D",1:"Volumen 3D"}],
        tr:["TR","ms",2,1000,1,6],ny:["Líneas de fase","",32,320,1,260],nz:["Particiones","",1,192,1,160],
        linea:["Líneas adquiridas","",0,41600,1,130]},
    limites:p=>({linea:p.ny*(p.volumen?p.nz:1)}),animar:"linea",
    acciones:{"Una línea más":p=>({linea:p.linea+1}),"Completar plano":p=>({linea:(Math.floor(p.linea/p.ny)+1)*p.ny}),
        "Terminar":p=>({linea:p.ny*(p.volumen?p.nz:1)}),"Desde cero":()=>({linea:0})},
    reto:"Termina el volumen y pasa a un corte 2D. Vuelve a 3D con 80 particiones y compara la duración total.",
    modelo:["Una excitación por línea, 260 muestras de lectura por línea. En 2D se adquiere un solo corte. En 3D se recorren Ny líneas en cada una de las Nz particiones del espacio k.",
        "Tiempo ideal = TR × Ny × Nz, con Nz = 1 para el corte 2D. Se excluyen aceleración, repeticiones de preparación, promedios y pausas. Los planos kz son codificaciones de frecuencia espacial.",
        "La animación comprime la adquisición en ocho segundos. El control de líneas permite avanzar de una en una."],
    calcular(p){
        const e=adquirir(p);
        const vistas=[progreso("Plano actual",p.ny,e.fila,"kx → 260 muestras por línea")];
        if(p.volumen) vistas.push(progreso("Progreso del volumen",e.planos,p.linea/p.ny,"Particiones kz"));
        return {datos:[["Repeticiones",e.total],["Tiempo total",num(e.segundos,3)+" s"],["Adquirido",pct(p.linea/e.total)]],
            vistas,inactivos:p.volumen?[]:["nz"],pista:"Plano "+(e.plano+1)+" de "+e.planos+" · "+e.muestras+" muestras · "+num(e.transcurrido,3)+" s transcurridos."};
    }
});
