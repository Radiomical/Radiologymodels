import { montar, dibujo, vista, num } from "./panel.js";
import { lectura, franjas } from "../fisica/muestreo.js";

montar("muestreo", {
    controles:{fov:["Campo de visión","mm",120,400,10,240],
        n:["Muestras adquiridas","",0,1,1,64,{32:"32",64:"64",128:"128",256:"256"}],
        modo:["Variable que se fija","",0,1,1,0,{0:"Gradiente G",1:"Tiempo T"}],
        g:["Gradiente G","mT/m",2,30,.5,10],t:["Tiempo T","ms",1,16,.5,4],
        ciclos:["Franjas por FOV","",1,120,1,24],
        factor:["Interpolación lineal","",0,1,1,2,{1:"Sin ampliar",2:"×2",4:"×4"}]},
    acciones:{"Mostrar aliasing":()=>({n:32,ciclos:24,factor:4}),"Adquirir 128":()=>({n:128}),
        "Quitar interpolación":()=>({factor:1})},
    reto:"Elige «Mostrar aliasing». Cambia solo la interpolación y después adquiere 128 muestras. Cuenta las franjas en cada imagen.",
    modelo:[
        "Con lectura constante y muestreo complejo, Δk = 1/FOV = (γ/2π) G Δt, T = N Δt y BW = 1/Δt. Fijados FOV y N, se elige G o T y se calcula la otra variable. El ejemplo ideal no impone límites de hardware.",
        "El píxel adquirido mide FOV/N. Interpolar por un factor m produce un paso de presentación FOV/(mN). La resolución efectiva también depende de la respuesta del sistema, el ruido y el filtrado.",
        "Las franjas se muestrean directamente en el espacio para ilustrar Nyquist. Por encima de N/2 ciclos por FOV aparecen frecuencias aparentes menores. Es un ejemplo unidimensional independiente de la formación de imagen por Fourier. En pantallas pequeñas la propia pantalla también limita el detalle visible."
    ],
    calcular(p) {
        const e = lectura(p.fov,p.n,p.modo ? {t:p.t} : {g:p.g});
        const f = franjas(p.n,p.ciclos,p.factor);
        // Una banda por muestra sin estirar un mapa de bits de una sola fila.
        const tira = (titulo,datos,pie)=>{
            const s = dibujo(320,112,titulo);
            s.setAttribute("shape-rendering","crispEdges");
            datos.forEach((v,i)=>{
                const gris = Math.round(v*255);
                s.trazar("rect",{x:i*320/datos.length,y:0,width:320/datos.length,height:112,
                    fill:"rgb("+gris+","+gris+","+gris+")"});
            });
            return vista(titulo,s,pie);
        };
        return {datos:[["Píxel adquirido",num(e.pixel,3)+" mm"],["Paso mostrado",num(e.pixel/p.factor,3)+" mm"],["Banda total",num(e.banda/1000,2)+" kHz"]],
            inactivos:[p.modo ? "g" : "t"],
            vistas:[tira("Muestreo adquirido",f.muestras,p.n+" muestras · límite "+p.n/2+" ciclos/FOV"),
                tira("Presentación",f.interpolada,p.n*p.factor+" puntos · "+f.aparente+" ciclos aparentes")],
            pista:"G = "+num(e.g,3)+" mT/m · T = "+num(e.t,3)+" ms · Δt = "+num(e.dt,2)+" µs. "+
                (p.ciclos>p.n/2 ? "Hay aliasing. La interpolación conserva el patrón ambiguo." :
                p.ciclos===p.n/2 ? "Justo en Nyquist, la fase inicial influye en el muestreo." : "El patrón queda por debajo de Nyquist.")};
    }
});
