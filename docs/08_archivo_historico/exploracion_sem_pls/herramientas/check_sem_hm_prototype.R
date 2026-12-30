# Comprobacion exclusivamente ficticia; nunca ejecuta sobre datos personales.
.libPaths(c("D:/TFG/tmp/R-sem-library", .libPaths()))
source("scripts/sem_dyadic_hm.R")
dir.create("docs/06_modelos_y_variable_objetivo/estudio_sem_q", recursive = TRUE, showWarnings = FALSE)
sink("docs/06_modelos_y_variable_objetivo/estudio_sem_q/VERIFICATION_SEM_HM.txt", split = TRUE)
cat("Comprobacion ficticia 2026-12-05\n")
cat("CSV de origen: encabezados solamente\n")
invisible(parse(file = "scripts/sem_dyadic_hm.R"))
stopifnot(length(ordered_items) == 38, length(unique(ordered_items)) == 38)
need_package("lavaan"); need_package("semTools"); need_package("jsonlite")
cat("lavaan", as.character(utils::packageVersion("lavaan")),
    "semTools", as.character(utils::packageVersion("semTools")), "\n")
set.seed(20261205)
n <- 250
U <- matrix(rnorm(n * 4), n, 4)
latent <- list(ANX_H = U[,1], AVO_H = .2*U[,1] + U[,2],
               ANX_M = .2*U[,1] + U[,3], AVO_M = .2*U[,2] + U[,4])
zH <- rnorm(n); zM <- .3*zH + rnorm(n)
latent$RAS7_H <- -.3*latent$ANX_H - .15*latent$ANX_M - .2*latent$AVO_H + zH
latent$RAS7_M <- -.3*latent$ANX_M - .15*latent$ANX_H - .2*latent$AVO_M + zM
continuous <- data.frame(matrix(NA_real_, n, 38)); names(continuous) <- ordered_items
for (f in names(factor_items)) for (nm in factor_items[[f]]) {
  continuous[[nm]] <- .8*latent[[f]] + rnorm(n, sd=.65)
}
ordinal <- continuous
for (nm in names(ordinal)) {
  # Tres categorias SOLO para acelerar esta prueba de ingenieria.
  # No redefine la copia/rango de los instrumentos reales (pendientes).
  thresholds <- c(-.6,.6)
  ordinal[[nm]] <- as.integer(cut(ordinal[[nm]], c(-Inf,thresholds,Inf)))
}
fC <- fit_cfa(continuous, "MLR")
fW <- fit_cfa(ordinal, "WLSMV")
for (f in list(fC, fW)) stopifnot(lavaan::lavInspect(f,"converged"), lavaan::lavInspect(f,"post.check"))
cat("AFC continuo MLR y ordinal WLSMV convergen y son admisibles.\n")
# Configural -> umbrales -> cargas -> interceptos con la misma muestra.
equal_steps <- list(character(), "thresholds", c("thresholds","loadings"),
                    c("thresholds","loadings","intercepts"))
syntaxes <- lapply(equal_steps, function(eq) invariance_syntax(ordinal, eq))
fits <- lapply(seq_along(syntaxes), function(i) {
  cat("Comprobando identificacion ordinal, paso", i, "\n")
  lavaan::cfa(syntaxes[[i]], data=ordinal, ordered=ordered_items,
              estimator="DWLS", parameterization="theta", missing="pairwise",
              meanstructure=TRUE, se="none", test="none")
})
stopifnot(all(vapply(fits, function(f) lavaan::lavInspect(f,"converged"), logical(1))))
cat("Secuencia ordinal de invarianza DWLS: convergencia; no se contrasta invarianza humana.\n")
cat("Estimando APIM con WLSMV robusto.\n")
fA <- fit_apim(ordinal, syntaxes[[3]], "WLSMV")
stopifnot(lavaan::lavInspect(fA,"converged"), lavaan::lavInspect(fA,"post.check"))
print(lavaan::lavTestWald(fA, constraints = role_constraints))
cat("APIM conserva medida y admite contraste conjunto por rol.\n")
# Claves: generar respuestas crudas con versiones ficticias y respuestas iguales.
raw <- as.data.frame(setNames(replicate(232, rep(NA, n), simplify=FALSE),
  names(read.csv("MANUAL/Dataset/dataset_parejas_v0_3.csv", check.names=FALSE))))
raw$relationship_id <- paste0("SYN_R",seq_len(n))
raw$person_id_H <- paste0("SYN_H",seq_len(n)); raw$person_id_M <- paste0("SYN_M",seq_len(n))
cfg <- scoring_config
cfg$instruments_confirmed <- TRUE; cfg$ras_max <- 5L
cfg$expected_versions[] <- c("SYN_TIPI", "SYN_ECR", "SYN_RAS")
for (field in names(cfg$expected_versions)) raw[[field]] <- jsonlite::toJSON(
  setNames(rep(list(cfg$expected_versions[[field]]),2),roles), auto_unbox=TRUE)
for (r in roles) {
  raw[item_names("tipi",1:10,r)] <- 1
  raw[item_names("ecr12",1:12,r)] <- 1
  raw[item_names("ras7",1:7,r)] <- 1
}
scored <- prepare_sem(raw, cfg, TRUE)
stopifnot(all(scored$big_five_n_H == 4), all(scored$apego_ansiedad_H == 1),
          all(scored$apego_evitacion_H == 2),
          all(abs(scored$satisfaccion_ras_H - 15/7) < 1e-12),
          all(raw$tipi_02_H == 1), all(scored$tipi_02_H == 7))
err <- tryCatch(prepare_sem(raw, scoring_config, TRUE), error=identity)
stopifnot(inherits(err,"error"))
raw$ecr12_01_H[1] <- 8
stopifnot(inherits(tryCatch(prepare_sem(raw,cfg,TRUE), error=identity),"error"))
ordinal$valor_familia_H <- rnorm(n, 3, 1); ordinal$valor_familia_M <- rnorm(n, 3.4,1)
ds <- add_drsa(ordinal)
stopifnot(abs(ds$center - mean(c(ordinal$valor_familia_H, ordinal$valor_familia_M))) < 1e-12,
          all(ds$data$xH2 == ds$data$xH^2))
fD <- lavaan::sem(drsa_syntax, data=ds$data,
                  ordered=grep("^ras7_",names(ds$data),value=TRUE),
                  estimator="WLSMV", parameterization="theta", fixed.x=TRUE,
                  missing="pairwise", meanstructure=TRUE)
stopifnot(lavaan::lavInspect(fD,"converged"),lavaan::lavInspect(fD,"post.check"))
cat("Scoring, bloqueo de copia sin confirmar, rangos, centro comun y DRSA: PASS.\n")
cat("No se ha hecho potencia, recuperacion Monte Carlo, validacion ni ajuste con personas.\n")
print(sessionInfo())
sink()
