import { montar, reloj, num } from "./panel.js";
import { precesion } from "../fisica/precesion.js";

montar("precesion", {
    controles:{b0:["Campo B₀","T",.5,4,.1,1.5],ref:["Referencia","MHz",0,180,.001,63.87],
        t:["Tiempo","ns",0,60,.1,12]},
    animar:"t",
    acciones:{"Seguir a Larmor":p=>({ref:precesion(p.b0,0,0).f}),"Referencia fija":()=>({ref:0}),
        "Girar más rápido":p=>({ref:precesion(p.b0,0,0).f+8})},
    reto:"Pulsa «Seguir a Larmor» y reproduce el giro. Prueba luego una referencia más rápida. ¿En qué sistema cambia de sentido el vector?",
    modelo:[
        "Se observa un vector transversal ya preparado, inicialmente en +x. En equilibrio la magnetización neta sería longitudinal. El ejemplo excluye relajación e inhomogeneidades.",
        "f₀ = 42,58 MHz/T · B₀. En el sistema rotatorio fᵣ = f₀ − fref. Una frecuencia en MHz multiplicada por un tiempo en ns y dividida entre 1000 da vueltas.",
        "Por convenio, una fase positiva se dibuja en sentido antihorario. Los ángulos se muestran acumulados. La animación ralentiza el tiempo físico y la referencia queda fija al modificar B₀."
    ],
    calcular({b0,ref,t}) {
        const e = precesion(b0,ref,t);
        const vista = (titulo,fase,ejes)=>reloj(titulo,[[Math.cos(fase),Math.sin(fase)]],ejes,num(fase*180/Math.PI)+"° acumulados");
        return {datos:[["Larmor",num(e.f,3)+" MHz"],["Giro relativo",num(e.diferencia,3)+" MHz"],["Tiempo",num(t)+" ns"]],
            vistas:[vista("Laboratorio",e.lab,["x","y"]),vista("Referencia rotatoria",e.rel,["x′","y′"])],
            pista:Math.abs(e.diferencia)<1e-9 ? "La referencia acompaña al vector. Su fase relativa permanece constante." :
                "Respecto a la referencia, la fase "+(e.diferencia>0?"aumenta":"disminuye")+" con el tiempo."};
    }
});
