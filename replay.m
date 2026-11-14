% Compare sheet 'Figure 1e' of the Source Data of PMC13099971 (Nat Commun 2026) with MATLAB's rng(0) randn stream.
%
% In MATLAB the draws are regenerated with rng(0); randn(13500,1) and checked against the copy stored in
% matlab_randn_seed0_draws.txt. GNU Octave's randn is a different algorithm and does not give MATLAB's
% stream, so under Octave the stored draws are used (the comparison with the published cells is the same).
%
% Recipes: value = a + b*z(position + Time), z = randn draws (1-based), Time = 1, 2, ...

fid = fopen('matlab_randn_seed0_draws.txt');
C = textscan(fid, '%f', 'CommentStyle', '#');
fclose(fid);
zfile = C{1};
if exist('OCTAVE_VERSION', 'builtin')
  z = zfile;
  printf('Octave: using the stored MATLAB draws (Octave randn differs from MATLAB randn).\n');
else
  rng(0);
  z = randn(13500, 1);
  printf('MATLAB: %d of %d regenerated draws equal the stored ones (max abs difference %.2e).\n', ...
         nnz(z == zfile), numel(z), max(abs(z - zfile)));
end
printf('first draws: %.4f %.4f %.4f\n', z(1:3));

P = dlmread('fig1e.csv', ',', 1, 0);       % Time, NO2, NO, O3
t = P(:, 1);
%        column  t0    t1    position  a         b
B = [     2,     1,    719,  11505,    4.71,     5.82;     % NO2 baseline
          3,     1,    712,  11456,    5.94,     6.29;     % NO  baseline
          2,  1759,   1947,   8799,    3009.963, -10.62];  % NO2 plateau
ok = 0; n = 0;
for k = 1:size(B, 1)
  tt = (B(k,2):B(k,3))';
  gen = B(k,5) + B(k,6) * z(B(k,4) + tt);
  pub = P(tt, B(k,1));
  good = abs(pub - gen) <= 5e-5 + 1e-9;
  printf('block %d (column %d, Time %d-%d): %d of %d cells reproduced\n', k, B(k,1), B(k,2), B(k,3), nnz(good), numel(good));
  ok = ok + nnz(good); n = n + numel(good);
end
printf('\n%d of %d claimed cells reproduced at 4 decimals.\n', ok, n);
