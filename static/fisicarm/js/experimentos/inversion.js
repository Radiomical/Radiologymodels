import { montar, grafica, serie, num, pct } from "./panel.js";
import { recuperar, anular } from "../fisica/inversion.js";

montar("inversion", {
    controles:{
        ti:["Tiempo TI","ms",0,4000,.01,210], modo:["Representación","",0,1,1,0,{0:"Con signo",1:"Magnitud"}],
        a:["T1 del tejido A","ms",100,5000,10,300], b:["T1 del tejido B","ms",100,5000,10,3500]
    },
    acciones:{"Anular A":p=>({ti:anular(p.a)}),"Anular B":p=>({ti:anular(p.b)}),
        "Cambiar signo / magnitud":p=>({modo:1-p.modo})},
    reto:"Anula A y cambia a magnitud. Desplaza TI a ambos lados del mínimo. ¿Qué información sobre la dirección de la magnetización se pierde?",
    modelo:[
        "Después de una inversión ideal de 180° desde el equilibrio, Mz/M₀ = 1 − 2 exp(−TI/T1). El cruce por cero ocurre en TI = T1 ln 2. El control aproxima ese tiempo a 0,01 ms.",
        "La segunda vista toma el valor absoluto de Mz/M₀. Representa la magnitud inmediatamente tras una lectura ideal de 90°, sin considerar el decaimiento durante TE.",
        "Los dos T1 son sintéticos y permiten comparar el principio de STIR y FLAIR. Se presupone recuperación completa antes de invertir, sin efectos de TR finito ni pulsos imperfectos."
    ],
    calcular({ti,a,b,modo}) {
        const f = (t,t1) => modo ? Math.abs(recuperar(t,t1)) : recuperar(t,t1);
        const curvas = [["Tejido A",a],["Tejido B",b]].map(([nombre,t1]) => {
            const puntos = serie(4000,t=>f(t,t1),400);
            puntos.push([anular(t1),0]);
            return [nombre,puntos.sort((u,v)=>u[0]-v[0])];
        });
        return {datos:[["Tejido A",pct(f(ti,a))],["Tejido B",pct(f(ti,b))],["TI",num(ti,2)+" ms"]],
            vistas:[grafica((modo ? "|Mz|/M₀" : "Mz/M₀")+" · TI (ms)",[0,4000],[modo ? 0 : -1,1],curvas,ti)],
            pista:"Anulación de A a "+num(anular(a),2)+" ms y de B a "+num(anular(b),2)+" ms. La línea vertical indica el TI elegido."};
    }
});
