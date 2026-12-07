package com.supptic.spamguard.ui;

import android.os.Bundle;
import android.os.Build;
import android.content.pm.PackageManager;
import android.view.View;
import android.widget.Toast;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;
import androidx.lifecycle.ViewModelProvider;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.progressindicator.LinearProgressIndicator;
import com.supptic.spamguard.R;
import com.supptic.spamguard.data.Resultat;
import com.supptic.spamguard.model.InfosModele;
import com.supptic.spamguard.viewmodel.AnalyseViewModel;

import java.util.Locale;

public class ModeleActivity extends AppCompatActivity {
    private static final String PERMISSION_RESEAU_LOCAL =
            "android.permission.ACCESS_LOCAL_NETWORK";

    private View contenu;
    private View progress;
    private View layoutErreur;
    private ActivityResultLauncher<String> demandePermissionReseauLocal;
    private AnalyseViewModel viewModel;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_modele);

        MaterialToolbar toolbar = findViewById(R.id.toolbar);
        toolbar.setNavigationOnClickListener(view -> finish());

        contenu = findViewById(R.id.contenu);
        progress = findViewById(R.id.progress);
        layoutErreur = findViewById(R.id.layoutErreur);

        viewModel = new ViewModelProvider(this)
                .get(AnalyseViewModel.class);
        demandePermissionReseauLocal = registerForActivityResult(
                new ActivityResultContracts.RequestPermission(), autorisee -> {
                    if (autorisee) {
                        viewModel.chargerInfos();
                    } else {
                        Toast.makeText(
                                this,
                                R.string.permission_reseau_refusee,
                                Toast.LENGTH_LONG).show();
                    }
                });
        viewModel.getInfos().observe(this, this::afficherEtat);
        findViewById(R.id.btnReessayer)
                .setOnClickListener(view -> chargerInfos());

        if (viewModel.getInfos().getValue() == null) {
            chargerInfos();
        }
    }

    private void chargerInfos() {
        if (Build.VERSION.SDK_INT >= 37
                && checkSelfPermission(PERMISSION_RESEAU_LOCAL)
                        != PackageManager.PERMISSION_GRANTED) {
            demandePermissionReseauLocal.launch(PERMISSION_RESEAU_LOCAL);
            return;
        }
        viewModel.chargerInfos();
    }

    private void afficherEtat(Resultat<InfosModele> resultat) {
        switch (resultat.etat) {
            case CHARGEMENT:
                progress.setVisibility(View.VISIBLE);
                layoutErreur.setVisibility(View.GONE);
                break;
            case SUCCES:
                progress.setVisibility(View.GONE);
                layoutErreur.setVisibility(View.GONE);
                contenu.setVisibility(View.VISIBLE);
                afficher(resultat.donnees);
                break;
            case ERREUR:
                progress.setVisibility(View.GONE);
                contenu.setVisibility(View.INVISIBLE);
                ((TextView) findViewById(R.id.tvErreur)).setText(resultat.message);
                layoutErreur.setVisibility(View.VISIBLE);
                break;
        }
    }

    private void afficher(InfosModele modele) {
        ((TextView) findViewById(R.id.tvAlgorithme)).setText(modele.getAlgorithme());
        ((TextView) findViewById(R.id.tvDate)).setText(
                getString(R.string.date_format, modele.getDateEntrainement()));

        remplirTuile(
                R.id.tuileExactitude,
                R.string.metrique_exactitude,
                R.string.aide_exactitude,
                modele.getExactitude());
        remplirTuile(
                R.id.tuilePrecision,
                R.string.metrique_precision,
                R.string.aide_precision,
                modele.getPrecisionSpam());
        remplirTuile(
                R.id.tuileRappel,
                R.string.metrique_rappel,
                R.string.aide_rappel,
                modele.getRappelSpam());
        remplirTuile(
                R.id.tuileF1,
                R.string.metrique_f1,
                R.string.aide_f1,
                modele.getF1Spam());

        ((TextView) findViewById(R.id.tvNbEntrainement)).setText(
                getString(R.string.nb_entrainement_format, modele.getNbEntrainement()));
        ((TextView) findViewById(R.id.tvNbTest)).setText(
                getString(R.string.nb_test_format, modele.getNbTest()));
    }

    /** Remplit une tuile incluse avec la valeur, son libellé et sa jauge. */
    private void remplirTuile(int idTuile, int libelle, int aide, double valeur) {
        View tuile = findViewById(idTuile);
        TextView tvValeur = tuile.findViewById(R.id.tvValeur);
        tvValeur.setText(String.format(Locale.FRANCE, "%.1f %%", valeur * 100));
        ((TextView) tuile.findViewById(R.id.tvLibelle)).setText(libelle);
        ((TextView) tuile.findViewById(R.id.tvAide)).setText(aide);
        ((LinearProgressIndicator) tuile.findViewById(R.id.barre))
                .setProgressCompat((int) Math.round(valeur * 100), true);
    }
}
