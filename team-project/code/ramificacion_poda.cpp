#include <vector>
#include <queue>
#include <algorithm>

using namespace std;

struct Nodo {
    vector<int> orden, pendientes;
    long long acumulado = 0, costo = 0, limite = 0;
};

static long long cota(const Nodo& nodo) {
    vector<int> pendientes = nodo.pendientes;
    sort(pendientes.begin(), pendientes.end());
    long long acumulado = nodo.acumulado, costo = nodo.costo;
    for (int t : pendientes) {
        acumulado += t;
        costo += acumulado;
    }
    return costo;
}

struct Comparar {
    bool operator()(const Nodo& a, const Nodo& b) const {
        if (a.limite != b.limite) return a.limite > b.limite;
        return a.orden.size() < b.orden.size();
    }
};

vector<int> ramificacionPoda(const vector<int>& tiempos) {
    priority_queue<Nodo, vector<Nodo>, Comparar> cola;
    Nodo raiz;
    raiz.pendientes = tiempos;
    raiz.limite = cota(raiz);
    cola.push(raiz);

    vector<int> mejor = tiempos;
    long long acumulado = 0, mejorCosto = 0;
    for (int t : tiempos) {
        acumulado += t;
        mejorCosto += acumulado;
    }

    while (!cola.empty()) {
        Nodo actual = cola.top();
        cola.pop();
        if (actual.limite >= mejorCosto) break;
        if (actual.pendientes.empty()) {
            mejor = actual.orden;
            mejorCosto = actual.costo;
            break;
        }
        for (size_t i = 0; i < actual.pendientes.size(); ++i) {
            Nodo hijo = actual;
            int t = hijo.pendientes[i];
            hijo.orden.push_back(t);
            hijo.pendientes.erase(hijo.pendientes.begin() + i);
            hijo.acumulado += t;
            hijo.costo += hijo.acumulado;
            hijo.limite = cota(hijo);
            if (hijo.limite < mejorCosto) cola.push(hijo);
        }
    }
    return mejor;
}
