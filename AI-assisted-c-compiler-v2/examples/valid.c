#include <stdio.h>

int main() {
    int a = 10 + 5;
    int b = 20;
    int unused_var = 99;

    if (a < b) {
        a = a + b;
    } else {
        b = b - 5;
    }

    printf("Result: %d\n", a);
    return 0;
}
