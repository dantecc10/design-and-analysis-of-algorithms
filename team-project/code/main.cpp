#include <iostream>
#include <vector>
#include <chrono>
#include <iomanip>

using namespace std;

vector<int> voraz(const vector<int>& tiempos);
vector<int> backtracking(const vector<int>& tiempos);
vector<int> ramificacionPoda(const vector<int>& tiempos);

void ejecutar(const char* nombre, vector<int> (*algoritmo)(const vector<int>&),
              const vector<int>& tiempos) {
    auto inicio = chrono::steady_clock::now();
    vector<int> orden = algoritmo(tiempos);
    auto fin = chrono::steady_clock::now();

    long long acumulado = 0, costo = 0;
    for (int t : orden) {
        acumulado += t;
        costo += acumulado;
    }

    cout << "\nTecnica: " << nombre << "\nSecuencia optima: ";
    for (int t : orden) cout << t << ' ';
    cout << "\nTiempo acumulado: " << costo << " minutos\n";
    cout << fixed << setprecision(6) << "Tiempo de ejecucion: "
         << chrono::duration<double, milli>(fin - inicio).count() << " ms\n";
}

int main() {
    int n;
    cout << "EL FONTANERO DILIGENTE\nNumero de reparaciones: ";
    if (!(cin >> n) || n <= 0 || n > 1000) {
        cout << "Numero no valido (1 a 1000).\n";
        return 1;
    }
    vector<int> tiempos(n);
    cout << "Duraciones en minutos (enteros positivos): ";
    for (int& t : tiempos) {
        if (!(cin >> t) || t <= 0) {
            cout << "Duracion no valida.\n";
            return 1;
        }
    }
    ejecutar("Voraz (SPT)", voraz, tiempos);
    ejecutar("Backtracking", backtracking, tiempos);
    ejecutar("Ramificacion y poda", ramificacionPoda, tiempos);
    return 0;
}
