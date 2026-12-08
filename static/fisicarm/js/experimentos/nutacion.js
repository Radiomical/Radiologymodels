import { montar, grafica, reloj, serie, num, pct } from "./panel.js";
import { nutacion } from "../fisica/nutacion.js";

montar("nutacion", {
    controles:{b1:["Amplitud B₁","µT",0,20,.001,5.871],t:["Duración","ms",0,3,.001,1]},
    animar:"t",
    acciones:{"≈ 90°":()=>({b1:5.871,t:1}),"≈ 180°":()=>({b1:5.871,t:2}),
        "Doble B₁ · mitad de tiempo":()=>({b1:11.742,t:.5})},
    reto:"Compara el pulso de 90° con el de doble amplitud y mitad de duración. Después aumenta la duración hasta que la componente x cambie de signo.",
    modelo:[
        "Desde M₀ en +z, un pulso rectangular en resonancia da α = γ B₁ t. La amplitud es la componente corrotante y γ = 2π · 42,58 · 10⁶ rad/s/T. Se convierten µT a T y ms a s.",
        "La fase del pulso se elige para inclinar el vector hacia +x. Mz/M₀ = cos α, Mx/M₀ = sen α. La magnitud transversal es |sen α|. Sin relajación ni desfase durante el pulso. Los atajos redondean B₁ a 0,001 µT."
    ],
    calcular({b1,t}) {
        const e = nutacion(b1,t);
        return {datos:[["Ángulo acumulado",num(e.grados,2)+"°"],["Mz / M₀",pct(e.z)],["|Mxy| / M₀",pct(Math.abs(e.x))]],
            vistas:[reloj("Sistema rotatorio",[[e.x,e.z]],["x","z"],"Magnetización de longitud unidad"),
                grafica("Componentes · duración (ms)",[0,3],[-1,1],[["Mz",serie(3,u=>nutacion(b1,u).z)],["Mx",serie(3,u=>nutacion(b1,u).x)]],t)],
            pista:"Área del pulso "+num(b1*t,4)+" µT·ms. La proyección con signo sobre x vale "+pct(e.x)+" de M₀."};
    }
});
