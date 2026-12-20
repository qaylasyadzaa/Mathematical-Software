% Program Segitiga Pascal Menggunakan Matriks
n = input('Masukkan jumlah baris: ');

% 1. Inisialisasi Matriks Persegi dengan Nol
% Menggunakan matriks memudahkan akses baris (i) dan kolom (j)
P = zeros(n, n);

for i = 1:n
    P(i, 1) = 1; % Elemen pertama setiap baris selalu 1
    for j = 2:i
        % Logika: Elemen saat ini adalah jumlah dari:
        % P(i-1, j-1) -> Elemen diagonal kiri atas
        % P(i-1, j)   -> Elemen tepat di atasnya
        P(i, j) = P(i-1, j-1) + P(i-1, j);
    end
end

% 2. Menampilkan Hasil dengan Format Centered (Segitiga Sama Kaki)
disp('Segitiga Pascal:');
for i = 1:n
    % Memberikan spasi di depan agar membentuk pola segitiga simetris
    fprintf('%s', repmat('  ', 1, n-i)); 
    for j = 1:i
        % Menampilkan angka dengan lebar karakter 4 agar rapi
        fprintf('%4d', P(i,j));
    end
    fprintf('\n'); % Pindah baris
end