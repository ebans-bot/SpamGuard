package com.supptic.spamguard.ui;

import android.content.Intent;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.res.ColorStateList;
import android.os.Bundle;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.ImageView;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.widget.ImageViewCompat;
import androidx.core.widget.NestedScrollView;
import androidx.lifecycle.ViewModelProvider;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.button.MaterialButtonToggleGroup;
import com.google.android.material.card.MaterialCardView;
import com.google.android.material.chip.Chip;
import com.google.android.material.progressindicator.LinearProgressIndicator;
import com.google.android.material.snackbar.Snackbar;
import com.google.android.material.textfield.TextInputLayout;
import com.supptic.spamguard.R;
import com.supptic.spamguard.model.EtatServeur;
import com.supptic.spamguard.model.ReponseAnalyse;
import com.supptic.spamguard.viewmodel.AnalyseViewModel;

public class MainActivity extends AppCompatActivity {
    private static final String PREFS_LANGUE = "spamguard_preferences";
    private static final String CLE_LANGUE = "langue_analyse";

    private AnalyseViewModel viewModel;
    private TextInputLayout tilMessage;
    private MaterialButton btnAnalyser;
    private LinearProgressIndicator progress;
    private MaterialCardView cardResultat;
    private MaterialButtonToggleGroup groupeLangue;
    private TextView tvAideLangue;
    private Chip chipServeur;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        tilMessage = findViewById(R.id.tilMessage);
        btnAnalyser = findViewById(R.id.btnAnalyser);
        progress = findViewById(R.id.progress);
        cardResultat = findViewById(R.id.cardResultat);
        groupeLangue = findViewById(R.id.groupeLangue);
        tvAideLangue = findViewById(R.id.tvAideLangue);
        chipServeur = findViewById(R.id.chipServeur);

        String langueEnregistree = getSharedPreferences(PREFS_LANGUE, MODE_PRIVATE)
                .getString(CLE_LANGUE, "en");
        groupeLangue.check("fr".equals(langueEnregistree)
                ? R.id.btnLangueFr : R.id.btnLangueEn);
        actualiserAideLangue();
        groupeLangue.addOnButtonCheckedListener((group, checkedId, isChecked) -> {
            if (isChecked) {
                getSharedPreferences(PREFS_LANGUE, MODE_PRIVATE).edit()
                        .putString(CLE_LANGUE, langueSelectionnee())
                        .apply();
                actualiserAideLangue();
                cardResultat.setVisibility(View.GONE);
            }
        });

        MaterialToolbar toolbar = findViewById(R.id.toolbar);
        toolbar.setOnMenuItemClickListener(item -> {
            if (item.getItemId() == R.id.action_historique) {
                startActivity(new Intent(this, HistoriqueActivity.class));
                return true;
            } else if (item.getItemId() == R.id.action_modele) {
                startActivity(new Intent(this, ModeleActivity.class));
                return true;
            }
            return false;
        });

        findViewById(R.id.btnColler)
                .setOnClickListener(view -> collerDepuisPressePapiers());
        findViewById(R.id.chipArnaque).setOnClickListener(view -> remplirExemple(true));
        findViewById(R.id.chipNormal).setOnClickListener(view -> remplirExemple(false));
        chipServeur.setOnClickListener(view -> viewModel.verifierServeur());

        viewModel = new ViewModelProvider(this).get(AnalyseViewModel.class);
        viewModel.getAnalyse().observe(this, resultat -> {
            switch (resultat.etat) {
                case CHARGEMENT:
                    progress.setVisibility(View.VISIBLE);
                    btnAnalyser.setEnabled(false);
                    break;
                case SUCCES:
                    progress.setVisibility(View.GONE);
                    btnAnalyser.setEnabled(true);
                    afficherResultat(resultat.donnees);
                    break;
                case ERREUR:
                    progress.setVisibility(View.GONE);
                    btnAnalyser.setEnabled(true);
                    Snackbar.make(findViewById(R.id.racine), resultat.message,
                                    Snackbar.LENGTH_LONG)
                            .setAction(R.string.reessayer, view -> lancerAnalyse())
                            .show();
                    break;
            }
        });
        viewModel.getEtatServeur().observe(this, this::afficherEtatServeur);
        btnAnalyser.setOnClickListener(view -> lancerAnalyse());
    }

    @Override
    protected void onResume() {
        super.onResume();
        viewModel.verifierServeur();
    }

    private void afficherEtatServeur(com.supptic.spamguard.data.Resultat<EtatServeur> resultat) {
        int blancTransparent = ContextCompat.getColor(this, R.color.on_primary_20);
        int vert = ContextCompat.getColor(this, R.color.safe);
        int rouge = ContextCompat.getColor(this, R.color.danger);

        switch (resultat.etat) {
            case CHARGEMENT:
                chipServeur.setText(R.string.serveur_verification);
                chipServeur.setChipBackgroundColor(ColorStateList.valueOf(blancTransparent));
                break;
            case SUCCES:
                if (resultat.donnees != null && "ok".equals(resultat.donnees.getStatut())) {
                    chipServeur.setText(R.string.serveur_en_ligne);
                    chipServeur.setChipBackgroundColor(ColorStateList.valueOf(vert));
                } else {
                    chipServeur.setText(R.string.serveur_hors_ligne);
                    chipServeur.setChipBackgroundColor(ColorStateList.valueOf(rouge));
                }
                break;
            case ERREUR:
                chipServeur.setText(R.string.serveur_hors_ligne);
                chipServeur.setChipBackgroundColor(ColorStateList.valueOf(rouge));
                break;
        }
    }

    private void lancerAnalyse() {
        String texte = tilMessage.getEditText().getText().toString().trim();
        if (texte.isEmpty()) {
            tilMessage.setError(getString(R.string.erreur_vide));
            return;
        }

        tilMessage.setError(null);
        cacherClavier();
        viewModel.analyser(texte, langueSelectionnee());
    }

    private String langueSelectionnee() {
        return groupeLangue.getCheckedButtonId() == R.id.btnLangueFr ? "fr" : "en";
    }

    private void actualiserAideLangue() {
        tvAideLangue.setText("fr".equals(langueSelectionnee())
                ? R.string.aide_modele_fr : R.string.aide_modele_en);
    }

    private void remplirExemple(boolean arnaque) {
        boolean francais = "fr".equals(langueSelectionnee());
        int ressource = francais
                ? (arnaque ? R.string.texte_exemple_arnaque_fr
                        : R.string.texte_exemple_normal_fr)
                : (arnaque ? R.string.texte_exemple_arnaque
                        : R.string.texte_exemple_normal);
        tilMessage.getEditText().setText(ressource);
    }

    private void afficherResultat(ReponseAnalyse reponse) {
        boolean spam = reponse.isSpam();
        int couleur = ContextCompat.getColor(
                this, spam ? R.color.danger : R.color.safe);
        int fond = ContextCompat.getColor(
                this, spam ? R.color.danger_container : R.color.safe_container);

        cardResultat.setCardBackgroundColor(fond);
        cardResultat.setStrokeColor(couleur);

        ImageView ivVerdict = findViewById(R.id.ivVerdict);
        ivVerdict.setImageResource(
                spam ? R.drawable.ic_dangerous : R.drawable.ic_check_circle);
        ivVerdict.setBackgroundTintList(ColorStateList.valueOf(couleur));
        ImageViewCompat.setImageTintList(
                ivVerdict,
                ColorStateList.valueOf(ContextCompat.getColor(this, R.color.on_primary)));

        TextView tvVerdict = findViewById(R.id.tvVerdict);
        tvVerdict.setText(spam ? R.string.verdict_spam : R.string.verdict_fiable);
        tvVerdict.setTextColor(couleur);
        TextView tvConfiance = findViewById(R.id.tvConfiance);
        tvConfiance.setText(
                getString(R.string.confiance_format, reponse.getConfiance()));
        boolean modeleFrancais = "fr".equals(reponse.getLangueModele());
        ((TextView) findViewById(R.id.tvModeleUtilise)).setText(
                getString(R.string.modele_utilise_format,
                        getString(modeleFrancais
                                ? R.string.modele_fr_nom : R.string.modele_en_nom)));
        TextView tvConseil = findViewById(R.id.tvConseil);
        tvConseil.setText(spam ? R.string.conseil_spam : R.string.conseil_fiable);

        LinearProgressIndicator barre = findViewById(R.id.barreConfiance);
        barre.setIndicatorColor(couleur);
        barre.setProgressCompat(0, false);
        barre.setProgressCompat(reponse.getConfiance(), true);

        cardResultat.setVisibility(View.VISIBLE);
        cardResultat.setAlpha(0f);
        cardResultat.setTranslationY(48f);
        cardResultat.animate().alpha(1f).translationY(0f).setDuration(350).start();

        NestedScrollView scroll = findViewById(R.id.scroll);
        scroll.post(() -> scroll.smoothScrollTo(0, cardResultat.getTop()));
    }

    private void collerDepuisPressePapiers() {
        ClipboardManager clipboard = getSystemService(ClipboardManager.class);
        if (clipboard != null
                && clipboard.hasPrimaryClip()
                && clipboard.getPrimaryClip() != null
                && clipboard.getPrimaryClip().getItemCount() > 0) {
            ClipData.Item item = clipboard.getPrimaryClip().getItemAt(0);
            tilMessage.getEditText().setText(item.coerceToText(this));
        } else {
            Snackbar.make(findViewById(R.id.racine), R.string.presse_papiers_vide,
                            Snackbar.LENGTH_SHORT)
                    .show();
        }
    }

    private void cacherClavier() {
        InputMethodManager inputMethodManager = getSystemService(InputMethodManager.class);
        if (inputMethodManager != null && getCurrentFocus() != null) {
            inputMethodManager.hideSoftInputFromWindow(
                    getCurrentFocus().getWindowToken(), 0);
        }
    }
}
