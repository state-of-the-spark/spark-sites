<?php
// Syntax check every PHP file in the plugin with the PHP parser (same check as php -l).
$n = 0; $bad = 0;
foreach (new RecursiveIteratorIterator(new RecursiveDirectoryIterator(WP_PLUGIN_DIR . '/spark-living', FilesystemIterator::SKIP_DOTS)) as $f) {
  if ('php' !== $f->getExtension()) { continue; }
  $n++;
  try { token_get_all(file_get_contents($f->getPathname()), TOKEN_PARSE); } catch (ParseError $e) { $bad++; echo $f->getFilename(), ':', $e->getLine(), ' ', $e->getMessage(), "\n"; }
}
echo "PHP ", PHP_VERSION, " linted=$n errors=$bad";
