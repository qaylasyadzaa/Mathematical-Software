%% ================================================================
%  ALGORITMA BELLMAN-FORD - SHORTEST PATH
%  Studi Kasus : Rute Bus Semanggi Surabaya
%  Mata Kuliah : Perangkat Lunak Matematika
%% ================================================================

clc; clear; close all;

%% ---- DEFINISI NODE ----------------------------------------------
%  1=T.Purabaya  2=Wonokromo  3=Joyoboyo
%  4=Darmo       5=Tunjungan  6=Embong Malang

nama_node = {'T.Purabaya','Wonokromo','Joyoboyo', ...
             'Darmo','Tunjungan','Embong Malang'};
N = length(nama_node);

%% ---- DEFINISI EDGE [asal, tujuan, bobot_km] --------------------
edges = [
    1, 2,  4;   % T.Purabaya  → Wonokromo
    1, 3,  9;   % T.Purabaya  → Joyoboyo  (langsung)
    2, 3,  3;   % Wonokromo   → Joyoboyo
    2, 4,  8;   % Wonokromo   → Darmo
    3, 4,  5;   % Joyoboyo    → Darmo
    3, 6,  7;   % Joyoboyo    → Embong Malang
    4, 5,  3;   % Darmo       → Tunjungan
    4, 6,  6;   % Darmo       → Embong Malang
    5, 6,  2;   % Tunjungan   → Embong Malang
];

M      = size(edges,1);
sumber = 1;
tujuan = 6;

%% ================================================================
%  BELLMAN-FORD
%% ================================================================
fprintf('\n========================================\n');
fprintf('   ALGORITMA BELLMAN-FORD\n');
fprintf('   Rute Bus Semanggi Surabaya\n');
fprintf('========================================\n');

INF  = Inf;
dist = INF * ones(1,N);
pred = zeros(1,N);
dist(sumber) = 0;

histori_dist = INF * ones(N-1, N);

fprintf('\n--- Relaksasi (maks %d iterasi) ---\n\n', N-1);

iter_selesai = N-1;
for iter = 1:N-1
    updated = false;
    for e = 1:M
        u = edges(e,1); v = edges(e,2); w = edges(e,3);
        if dist(u) + w < dist(v)
            dist(v) = dist(u) + w;
            pred(v) = u;
            updated = true;
        end
    end
    histori_dist(iter,:) = dist;

    fprintf('Iterasi %d: ', iter);
    for i = 1:N
        if dist(i)==INF, fprintf('%s=INF  ',nama_node{i});
        else,            fprintf('%s=%dkm  ',nama_node{i},dist(i)); end
    end
    fprintf('\n');

    if ~updated
        iter_selesai = iter;
        fprintf('\n>> Konvergen di iterasi %d.\n\n', iter);
        break;
    end
end

% Deteksi siklus negatif
for e = 1:M
    u=edges(e,1); v=edges(e,2); w=edges(e,3);
    if dist(u)+w < dist(v)
        fprintf('PERINGATAN: Siklus negatif terdeteksi!\n'); return;
    end
end

% Rekonstruksi jalur
jalur = []; node = tujuan;
while node ~= 0
    jalur = [node, jalur];
    if node == sumber, break; end
    node = pred(node);
end

str_jalur = '';
for k = 1:length(jalur)
    str_jalur = [str_jalur, nama_node{jalur(k)}];
    if k < length(jalur), str_jalur = [str_jalur, ' → ']; end
end

fprintf('========================================\n');
fprintf('HASIL: %s\n', str_jalur);
fprintf('JARAK: %d km\n', dist(tujuan));
fprintf('========================================\n\n');

%% ================================================================
%  FIGURE 1 — TABEL ITERASI (digambar manual dengan patch+text)
%% ================================================================
fig1 = figure('Name','Tabel Iterasi Bellman-Ford', ...
    'NumberTitle','off','Color',[0.97 0.97 0.99], ...
    'Position',[30 350 920 400]);

ax1 = axes('Parent',fig1,'Position',[0 0 1 1]);
axis(ax1,'off'); hold(ax1,'on');
xlim(ax1,[0 1]); ylim(ax1,[0 1]);

% ---- Layout parameter tabel ------------------------------------
n_iter  = iter_selesai;          % baris data
n_col   = N;                     % kolom data
% tambah kolom ke-0 untuk label "Iterasi X"
tot_col = n_col + 1;
tot_row = n_iter + 1;            % +1 untuk header

margin_l = 0.04;
margin_r = 0.02;
margin_t = 0.18;
margin_b = 0.14;

tbl_w  = 1 - margin_l - margin_r;
tbl_h  = 1 - margin_t - margin_b;
col_w  = tbl_w / tot_col;
row_h  = tbl_h / tot_row;

% Warna
c_header   = [0.22 0.35 0.62];   % biru tua (header)
c_label    = [0.33 0.45 0.70];   % biru sedang (kolom iterasi)
c_inf      = [0.95 0.93 0.93];   % merah muda muda (INF)
c_jalur    = [0.80 0.93 0.80];   % hijau muda (node di jalur)
c_tujuan   = [0.65 0.88 0.65];   % hijau (tujuan)
c_sumber_c = [0.88 0.82 0.97];   % ungu muda (sumber)
c_biasa    = [1.00 1.00 1.00];   % putih biasa
c_stripe   = [0.96 0.97 1.00];   % biru sangat muda (stripe)

% Tentukan kolom mana yang merupakan node di jalur
is_jalur_col = false(1, n_col);
for k = 1:length(jalur)
    is_jalur_col(jalur(k)) = true;
end

% ---- Gambar sel header -----------------------------------------
for c = 0:n_col
    x0 = margin_l + c*col_w;
    y0 = 1 - margin_t - row_h;
    patch(ax1, [x0 x0+col_w x0+col_w x0], [y0 y0 y0+row_h y0+row_h], ...
        c_header, 'EdgeColor','white','LineWidth',0.8);
    if c == 0
        lbl = 'Iterasi';
    else
        lbl = nama_node{c};
    end
    text(ax1, x0+col_w/2, y0+row_h/2, lbl, ...
        'HorizontalAlignment','center','VerticalAlignment','middle', ...
        'FontSize',9,'FontWeight','bold','Color','white');
end

% ---- Gambar sel data -------------------------------------------
for r = 1:n_iter
    for c = 0:n_col
        x0 = margin_l + c*col_w;
        y0 = 1 - margin_t - (r+1)*row_h;

        % Pilih warna latar
        if c == 0
            bg = c_label;
            fc = 'white';
            fw = 'bold';
        else
            val = histori_dist(r, c);
            if val == INF
                bg = c_inf;
                fc = [0.65 0.10 0.10];
                fw = 'normal';
            elseif c == sumber
                bg = c_sumber_c;
                fc = [0.30 0.10 0.55];
                fw = 'bold';
            elseif c == tujuan && val < INF
                bg = c_tujuan;
                fc = [0.05 0.40 0.05];
                fw = 'bold';
            elseif is_jalur_col(c) && val < INF
                bg = c_jalur;
                fc = [0.05 0.35 0.05];
                fw = 'normal';
            elseif mod(r,2)==0
                bg = c_stripe;
                fc = [0.15 0.15 0.15];
                fw = 'normal';
            else
                bg = c_biasa;
                fc = [0.15 0.15 0.15];
                fw = 'normal';
            end
        end

        patch(ax1, [x0 x0+col_w x0+col_w x0], [y0 y0 y0+row_h y0+row_h], ...
            bg, 'EdgeColor',[0.80 0.80 0.88],'LineWidth',0.5);

        % Teks sel
        if c == 0
            txt = sprintf('Iterasi  %d', r);
        else
            val = histori_dist(r,c);
            if val == INF, txt = '∞';
            else,          txt = sprintf('%g km', val); end
        end
        text(ax1, x0+col_w/2, y0+row_h/2, txt, ...
            'HorizontalAlignment','center','VerticalAlignment','middle', ...
            'FontSize',9,'FontWeight',fw,'Color',fc);
    end
end

% ---- Border luar tabel -----------------------------------------
bx = margin_l; by = 1-margin_t-tot_row*row_h;
bw = tbl_w;    bh = tot_row*row_h;
rectangle(ax1,'Position',[bx by bw bh], ...
    'EdgeColor',[0.22 0.35 0.62],'LineWidth',1.5,'FaceColor','none');

% ---- Judul dan keterangan --------------------------------------
text(ax1, 0.5, 0.96, 'Tabel Iterasi Relaksasi — Algoritma Bellman-Ford', ...
    'HorizontalAlignment','center','FontSize',13,'FontWeight','bold', ...
    'Color',[0.15 0.25 0.50]);
text(ax1, 0.5, 0.90, 'Rute Bus Semanggi Surabaya', ...
    'HorizontalAlignment','center','FontSize',10,'Color',[0.35 0.35 0.55]);

% Legend warna
ly = margin_b*0.55;
items = {c_sumber_c,'Sumber'; c_tujuan,'Tujuan'; ...
         c_jalur,'Node jalur terpendek'; c_inf,'Belum terjangkau (∞)'};
lx_start = 0.06;
for ii = 1:size(items,1)
    lxi = lx_start + (ii-1)*0.23;
    patch(ax1,[lxi lxi+0.03 lxi+0.03 lxi],[ly ly ly+0.04 ly+0.04], ...
        items{ii,1},'EdgeColor',[0.6 0.6 0.6],'LineWidth',0.5);
    text(ax1, lxi+0.04, ly+0.02, items{ii,2}, ...
        'VerticalAlignment','middle','FontSize',8,'Color',[0.25 0.25 0.25]);
end

text(ax1, 0.5, 0.05, ...
    sprintf('Jalur terpendek: %s   |   Total: %d km', str_jalur, dist(tujuan)), ...
    'HorizontalAlignment','center','FontSize',9,'FontWeight','bold', ...
    'Color',[0.10 0.35 0.10]);

hold(ax1,'off');

%% ================================================================
%  FIGURE 2 — GRAF (semua panah pakai quiver/plot di axes-space)
%% ================================================================
fig2 = figure('Name','Graf Bellman-Ford — Bus Semanggi Surabaya', ...
    'NumberTitle','off','Color',[0.96 0.97 1.00], ...
    'Position',[30 50 920 480]);

ax2 = axes('Parent',fig2);
hold(ax2,'on'); axis(ax2,'off'); axis(ax2,'equal');

% Koordinat node dalam axes (unit bebas, mis. 0–10)
pos = [1.0, 5.0;   % 1 T.Purabaya
       3.5, 7.5;   % 2 Wonokromo
       5.5, 7.5;   % 3 Joyoboyo
       7.5, 8.5;   % 4 Darmo
       9.0, 6.5;   % 5 Tunjungan
       9.5, 3.5];  % 6 Embong Malang

xlim(ax2,[-0.5 11.5]); ylim(ax2,[1.5 10.5]);

% Jari-jari node (dalam unit axes)
R = 0.52;

% ---- Fungsi: titik di tepi lingkaran ke arah (tx,ty) --------
edge_pt = @(cx,cy,tx,ty,r) deal( ...
    cx + r*(tx-cx)/sqrt((tx-cx)^2+(ty-cy)^2), ...
    cy + r*(ty-cy)/sqrt((tx-cx)^2+(ty-cy)^2) );

% ---- Gambar edge -----------------------------------------------
clr_path  = [0.10 0.45 0.80];
clr_other = [0.72 0.72 0.80];

for e = 1:M
    u = edges(e,1); v = edges(e,2); w = edges(e,3);
    cx1=pos(u,1); cy1=pos(u,2);
    cx2=pos(v,1); cy2=pos(v,2);

    % Tepi lingkaran asal & tujuan
    [x1,y1] = edge_pt(cx1,cy1,cx2,cy2,R);
    [x2,y2] = edge_pt(cx2,cy2,cx1,cy1,R);

    on_path = false;
    for k = 1:length(jalur)-1
        if jalur(k)==u && jalur(k+1)==v, on_path=true; break; end
    end

    if on_path
        clr=clr_path; lw=3.5; ls='-';
    else
        clr=clr_other; lw=1.2; ls='--';
    end

    % Gambar garis
    plot(ax2,[x1 x2],[y1 y2],'Color',clr,'LineWidth',lw,'LineStyle',ls);

    % Ujung panah manual (segitiga kecil)
    ang = atan2(y2-y1, x2-x1);
    hs  = 0.22;   % panjang kepala panah
    ha  = 0.38;   % setengah lebar kepala
    px  = [x2, x2-hs*cos(ang)+ha*sin(ang), x2-hs*cos(ang)-ha*sin(ang), x2];
    py  = [y2, y2-hs*sin(ang)-ha*cos(ang), y2-hs*sin(ang)+ha*cos(ang), y2];
    fill(ax2, px, py, clr, 'EdgeColor',clr,'LineWidth',0.5);

    % Label bobot — geser tegak lurus garis agar tidak tumpuk
    xm = (x1+x2)/2; ym = (y1+y2)/2;
    perp_ang = ang + pi/2;
    offset   = 0.30;
    xm = xm + offset*cos(perp_ang);
    ym = ym + offset*sin(perp_ang);

    if on_path
        bg_lbl=[0.88 0.95 1.00]; fc_lbl=[0.05 0.30 0.65]; fw_lbl='bold';
    else
        bg_lbl=[1 1 1]; fc_lbl=[0.40 0.40 0.50]; fw_lbl='normal';
    end
    text(ax2, xm, ym, sprintf('%d km',w), ...
        'HorizontalAlignment','center','VerticalAlignment','middle', ...
        'FontSize',8,'FontWeight',fw_lbl,'Color',fc_lbl, ...
        'BackgroundColor',bg_lbl,'Margin',2, ...
        'EdgeColor',[0.80 0.83 0.90],'LineWidth',0.4);
end

% ---- Gambar node ------------------------------------------------
theta = linspace(0,2*pi,80);

for i = 1:N
    cx=pos(i,1); cy=pos(i,2);

    if i==sumber
        fc=[0.90 0.84 0.99]; ec=[0.42 0.18 0.72]; lw=2.8;
    elseif i==tujuan
        fc=[0.80 0.96 0.84]; ec=[0.08 0.52 0.22]; lw=2.8;
    elseif any(jalur==i)
        fc=[0.78 0.90 1.00]; ec=[0.10 0.42 0.78]; lw=2.2;
    else
        fc=[0.92 0.93 0.98]; ec=[0.55 0.60 0.75]; lw=1.2;
    end

    % Bayangan tipis
    fill(ax2, cx+R*cos(theta)+0.06, cy+R*sin(theta)-0.06, ...
        [0.80 0.80 0.85], 'EdgeColor','none');
    % Lingkaran node
    fill(ax2, cx+R*cos(theta), cy+R*sin(theta), fc, ...
        'EdgeColor',ec,'LineWidth',lw);

    % Nomor node (kecil, di dalam)
    text(ax2, cx, cy+0.12, nama_node{i}, ...
        'HorizontalAlignment','center','VerticalAlignment','middle', ...
        'FontSize',9,'FontWeight','bold','Color',[0.10 0.10 0.20]);

    % Jarak di bawah nama
    if dist(i)==INF, dlbl='∞';
    else,            dlbl=sprintf('%d km',dist(i)); end
    text(ax2, cx, cy-0.18, dlbl, ...
        'HorizontalAlignment','center','VerticalAlignment','middle', ...
        'FontSize',8,'FontAngle','italic','Color',[0.30 0.30 0.45]);
end

% ---- Judul -----------------------------------------------------
title(ax2, sprintf('Graf Rute Bus Semanggi Surabaya — Bellman-Ford\n%s  ( %d km )', ...
    str_jalur, dist(tujuan)), ...
    'FontSize',12,'FontWeight','bold','Color',[0.10 0.20 0.50]);

% ---- Legend (kotak di pojok kiri bawah) -------------------------
lx0=0.05; ly0=2.05; lbox_w=2.2; lbox_h=2.2;
rectangle(ax2,'Position',[lx0 ly0 lbox_w lbox_h], ...
    'FaceColor',[0.97 0.97 1.00],'EdgeColor',[0.70 0.72 0.82],'LineWidth',0.8);

text(ax2, lx0+lbox_w/2, ly0+lbox_h-0.20, 'Keterangan', ...
    'HorizontalAlignment','center','FontSize',9,'FontWeight','bold', ...
    'Color',[0.15 0.20 0.50]);

% Garis jalur terpendek
plot(ax2,[lx0+0.15 lx0+0.65],[ly0+lbox_h-0.60 ly0+lbox_h-0.60], ...
    'Color',clr_path,'LineWidth',3);
text(ax2, lx0+0.75, ly0+lbox_h-0.60,'Jalur terpendek', ...
    'VerticalAlignment','middle','FontSize',8);

% Garis rute lain
plot(ax2,[lx0+0.15 lx0+0.65],[ly0+lbox_h-1.00 ly0+lbox_h-1.00], ...
    'Color',clr_other,'LineWidth',1.2,'LineStyle','--');
text(ax2, lx0+0.75, ly0+lbox_h-1.00,'Rute lain', ...
    'VerticalAlignment','middle','FontSize',8);

% Node sumber
fill(ax2, lx0+0.38+0.18*cos(theta), ly0+lbox_h-1.45+0.18*sin(theta), ...
    [0.90 0.84 0.99],'EdgeColor',[0.42 0.18 0.72],'LineWidth',1.8);
text(ax2, lx0+0.75, ly0+lbox_h-1.45,'Node sumber', ...
    'VerticalAlignment','middle','FontSize',8);

% Node tujuan
fill(ax2, lx0+0.38+0.18*cos(theta), ly0+lbox_h-1.88+0.18*sin(theta), ...
    [0.80 0.96 0.84],'EdgeColor',[0.08 0.52 0.22],'LineWidth',1.8);
text(ax2, lx0+0.75, ly0+lbox_h-1.88,'Node tujuan', ...
    'VerticalAlignment','middle','FontSize',8);

hold(ax2,'off');

%% ================================================================
%  FIGURE 3 — BAR CHART (tetap, sudah oke)
%% ================================================================
fig3 = figure('Name','Jarak Terpendek ke Setiap Halte', ...
    'NumberTitle','off','Color',[0.97 0.97 1.00], ...
    'Position',[500 350 600 360]);

ax3 = axes('Parent',fig3);
jarak_final = dist; jarak_final(isinf(jarak_final)) = 0;

warna_bar = repmat([0.68 0.86 0.98], N, 1);
warna_bar(sumber,:) = [0.78 0.68 0.96];
warna_bar(tujuan,:) = [0.68 0.92 0.76];
for k = 2:length(jalur)-1
    warna_bar(jalur(k),:) = [0.45 0.72 0.90];
end

b = bar(ax3, jarak_final, 'FaceColor','flat');
b.CData = warna_bar;
b.EdgeColor = [0.35 0.40 0.60];
b.LineWidth = 0.8;

set(ax3,'XTickLabel',nama_node,'XTickLabelRotation',15, ...
    'FontSize',10,'YGrid','on','GridAlpha',0.25, ...
    'Color','white','Box','off','GridColor',[0.75 0.78 0.90]);

xlabel(ax3,'Halte / Titik','FontSize',11,'FontWeight','bold');
ylabel(ax3,'Jarak dari Sumber (km)','FontSize',11,'FontWeight','bold');
title(ax3,'Jarak Terpendek dari T.Purabaya ke Setiap Halte', ...
    'FontSize',12,'FontWeight','bold','Color',[0.10 0.20 0.50]);

for i = 1:N
    if jarak_final(i) > 0
        text(ax3, i, jarak_final(i)+0.2, sprintf('%g km',jarak_final(i)), ...
            'HorizontalAlignment','center','FontSize',9, ...
            'FontWeight','bold','Color',[0.15 0.20 0.50]);
    end
end
ylim(ax3,[0, max(jarak_final)+2.5]);

fprintf('Visualisasi selesai:\n');
fprintf('  Figure 1 : Tabel Iterasi\n');
fprintf('  Figure 2 : Graf + Jalur Terpendek\n');
fprintf('  Figure 3 : Bar Chart\n\n');