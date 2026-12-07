#include <vector>
#include <algorithm>

using namespace std;

vector<int> voraz(const vector<int>& tiempos) {
    vector<int> orden = tiempos;
    sort(orden.begin(), orden.end());
    return orden;
}
