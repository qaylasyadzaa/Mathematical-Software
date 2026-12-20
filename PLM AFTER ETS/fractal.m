%% Program Fraktal Mandelbrot
clear; clc; clf;

% 1. Parameter Visualisasi
max_iter = 100;    % Kedalaman detail (semakin tinggi, semakin detail)
res = 800;         % Resolusi gambar (800x800 pixel)

% 2. Membuat Bidang Kompleks (Domain Matriks)
% Kita membuat koordinat x (real) dan y (imajiner)
x = linspace(-2.1, 0.6, res);
y = linspace(-1.2, 1.2, res);
[X, Y] = meshgrid(x, y);

% Menggabungkan X dan Y menjadi matriks bilangan kompleks C
C = X + 1i*Y; 

% Inisialisasi Z dengan nol, dan M untuk menyimpan jumlah iterasi
Z = zeros(size(C));
M = zeros(size(C));

% 3. Algoritma Iterasi (Inti Matematika)
for k = 1:max_iter
    % Mencari titik yang belum "kabur" (divergen) ke tak hingga
    % Titik dikatakan aman jika modulusnya |Z| <= 2
    mask = abs(Z) <= 2;
    
    % Rumus rekursif Mandelbrot: Z_{n+1} = Z_n^2 + C
    Z(mask) = Z(mask).^2 + C(mask);
    
    % Mencatat pada iterasi ke berapa titik tersebut tetap stabil
    M(mask) = k;
end

% 4. Visualisasi
imagesc(x, y, M);      % Menampilkan matriks M sebagai gambar berwarna
colormap([jet(max_iter); 0 0 0]); % Memberi warna (hitam untuk titik yang stabil)
axis image;            % Memastikan rasio aspek gambar tetap proporsional
title('Himpunan Mandelbrot');
xlabel('Real');
ylabel('Imajiner');
colorbar;              % Menampilkan skala warna berdasarkan jumlah iterasi