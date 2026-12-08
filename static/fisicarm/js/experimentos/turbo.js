import { montar, grafica, imagen, num, pct } from "./panel.js";
import { tren } from "../fisica/turbo.js";

montar("turbo",{
    controles:{factor:["Factor turbo","",0,1,1,8,{1:"1",2:"2",4:"4",8:"8",16:"16",32:"32"}],
        central:["Eco central","",1,8,1,4],esp:["Espaciado","ms",3,20,1,10],t2:["T2","ms",30,200,5,80]},
    limites:p=>({central:p.factor}),
    acciones:{"Eco único":()=>({factor:1,central:1}),"Centro temprano":()=>({factor:16,central:1}),
        "Centro tardío":()=>({factor:16,central:12})},
    reto:"Compara las dos imágenes con un solo eco. Elige centro temprano y aumenta el espaciado. Fíjate en las barras, los bordes y las oscilaciones.",
    modelo:["Se recorren 128 líneas ky. En cada TR se adquiere una línea por eco. El número de trenes es 128 dividido por el factor turbo. El primer eco llega tras un espaciado. TE efectivo = número del eco central × espaciado.",
        "Cada eco llena un segmento de líneas consecutivas a lo largo de los TR. El orden se desplaza de forma cíclica para que ky = 0 ocupe el eco elegido. El gráfico recorre ky de −64 a 63.",
        "Cada línea compleja se multiplica por exp(−TE de la línea/T2) antes de la inversa 2D. La referencia aplica un único TE efectivo a toda la matriz. Misma ventana de intensidad, un solo T2 y pulsos ideales. No se simulan ecos estimulados ni ángulos variables."],
    calcular(p){
        const e=tren(p), puntos=[];
        for(let k=-64;k<64;k++){
            const t=e.ecos[(k+128)%128]*p.esp;
            puntos.push([k,t],[k+1,t]);
        }
        return {datos:[["TE efectivo",e.te+" ms"],["Trenes",e.trenes],["Señal central",pct(Math.exp(-e.te/p.t2))]],
            vistas:[imagen("TE uniforme",e.referencia,e.lado,"Referencia al mismo TE efectivo"),
                imagen("Tren de ecos",e.salida,e.lado,"Reconstrucción con T2 por línea"),
                grafica("TE (ms) · línea ky",[-64,64],[0,p.factor*p.esp],[["Tiempo de cada línea",puntos]],0)],
            pista:"El eco "+p.central+" llena el centro. El tren acaba a los "+num(p.factor*p.esp)+" ms. Cada eco aporta "+e.trenes+" líneas entre todos los trenes."};
    }
});
