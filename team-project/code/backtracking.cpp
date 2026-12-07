#include <vector>
#include <algorithm>
#include <limits>

using namespace std;

static long long cota(long long costo, long long acumulado,
                      vector<int> pendientes) {
    sort(pendientes.begin(), pendientes.end());
    for (int t : pendientes) {
        acumulado += t;
        costo += acumulado;
    }
    return costo;
}

static void buscar(const vector<int>& tiempos, vector<bool>& usados,
                   vector<int>& actual, vector<int>& mejor,
                   long long acumulado, long long costo, long long& mejorCosto) {
    if (actual.size() == tiempos.size()) {
        if (costo < mejorCosto) {
            mejorCosto = costo;
            mejor = actual;
        }
        return;
    }

    vector<int> pendientes;
    for (size_t i = 0; i < tiempos.size(); ++i)
        if (!usados[i]) pendientes.push_back(tiempos[i]);
    if (cota(costo, acumulado, pendientes) >= mejorCosto) return;

    for (size_t i = 0; i < tiempos.size(); ++i) {
        if (usados[i]) continue;
        usados[i] = true;
        actual.push_back(tiempos[i]);
        long long nuevoAcumulado = acumulado + tiempos[i];
        buscar(tiempos, usados, actual, mejor, nuevoAcumulado,
               costo + nuevoAcumulado, mejorCosto);
        actual.pop_back();
        usados[i] = false;
    }
}

vector<int> backtracking(const vector<int>& tiempos) {
    vector<bool> usados(tiempos.size(), false);
    vector<int> actual, mejor;
    long long mejorCosto = numeric_limits<long long>::max();
    buscar(tiempos, usados, actual, mejor, 0, 0, mejorCosto);
    return mejor;
}
