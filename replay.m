% Regenerate the rollangle column of Table S1, "Test Data under Steady-State Cornering Condition",
% in the Supplementary Materials of Wu, Wang, Li and Zhu, "Vehicle Sideslip Angle Estimation Using
% Deep Reinforcement Learning Combined with Unscented Kalman Filter", Sensors 25: 7489 (2025),
% https://doi.org/10.3390/s25247489. Runs in MATLAB and in GNU Octave.
%
%   rng(21);  z = randn(973, 1);
%   rollangle = double(single(level)) + 0.2 * z      (level: levels.csv, steps of 0.02)
%
% MATLAB: rng(21) is the Mersenne Twister seeded with 21; randn is MATLAB's own.
% Octave's randn is a different algorithm, so there the same Mersenne Twister state
% (mt19937_seed21_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

n = 973;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(n, 'mt19937_seed21_state.txt');
else
  rng(21);
  z = randn(n, 1);
end
fprintf('first draws z(1:4): %.4f %.4f %.4f %.4f\n', z(1:4));

% levels.csv: level, rows (runs in table order)
L = dlmread('levels.csv', ',', 1, 0);
level = repelem(L(:, 1), L(:, 2));
gen = double(single(level)) + 0.2 * z;

% published rollangle as printed (column 5 of the transcription, read as text)
fid = fopen('table_s1_steady_state_cornering.csv');
fgetl(fid);
C = textscan(fid, '%s %s %s %s %s', 'Delimiter', ',');
fclose(fid);
txt = C{5};

ok = 0;
for i = 1:n
  % Excel's General format in an 8-character cell: most decimals that fit, trailing zeros dropped
  for dec = 10:-1:0
    s = sprintf('%.*f', dec, gen(i));
    if any(s == '.')
      s = regexprep(s, '0+$', '');
      s = regexprep(s, '\.$', '');
    end
    if strcmp(s, '-0'), s = '0'; end
    if length(s) <= 8, break; end
  end
  ok = ok + strcmp(s, txt{i});
end
fprintf('largest |published - generated|: %.2e\n', max(abs(str2double(txt) - gen)));
fprintf('%d of %d cells reproduced in MATLAB/Octave (printed as Excel General, 8 characters).\n', ok, n);
