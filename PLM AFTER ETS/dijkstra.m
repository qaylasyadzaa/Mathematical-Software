%% PROGRAM ALGORITMA DIJKSTRA
clear; clc;

% 1. DEFINISI GRAF (Matriks Ketetanggaan)
% G(i,j) adalah bobot/jarak antara node i ke node j
% Jika 0, artinya tidak ada koneksi langsung
G = [0  4  2  0  0;
     4  0  1  5  0;
     2  1  0  8  10;
     0  5  8  0  2;
     0  0  10 2  0];

startNode = 1; % Titik awal
targetNode = 5; % Titik tujuan (opsional, untuk melihat jalur)

% 2. ALGORITMA DIJKSTRA
n = size(G, 1);
dist = inf(1, n);    
prev = zeros(1, n);  
visited = false(1, n);

dist(startNode) = 0;

for i = 1:n
    % Cari node dengan jarak terkecil yang belum dikunjungi
    tempDist = dist;
    tempDist(visited) = inf;
    [minVal, u] = min(tempDist);
    
    if minVal == inf
        break; 
    end
    
    visited(u) = true;
    
    % Update jarak tetangga
    neighbors = find(G(u, :) > 0);
    for v = neighbors
        alt = dist(u) + G(u, v);
        if alt < dist(v)
            dist(v) = alt;
            prev(v) = u;
        end
    end
end

% 3. MENAMPILKAN HASIL
fprintf('--- HASIL ALGORITMA DIJKSTRA ---\n');
fprintf('Jarak terpendek dari Node %d ke semua node:\n', startNode);
for i = 1:n
    fprintf('Ke Node %d: %g\n', i, dist(i));
end

% Rekonstruksi Jalur Terpendek ke Target
path = [];
curr = targetNode;
while curr ~= 0
    path = [curr, path];
    curr = prev(curr);
end

fprintf('\nJalur terpendek ke Node %d: ', targetNode);
if dist(targetNode) == inf
    fprintf('Tidak ada jalur.\n');
else
    fprintf('%s\n', strjoin(string(path), ' -> '));
end