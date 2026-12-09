package com.supptic.spamguard.data;

import android.util.Log;

import androidx.annotation.NonNull;
import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;

import com.google.gson.JsonParser;
import com.supptic.spamguard.model.Analyse;
import com.supptic.spamguard.model.EtatServeur;
import com.supptic.spamguard.model.InfosModele;
import com.supptic.spamguard.model.ReponseAnalyse;
import com.supptic.spamguard.model.RequeteAnalyse;
import com.supptic.spamguard.network.ApiService;
import com.supptic.spamguard.network.RetrofitClient;

import java.util.ArrayList;
import java.util.List;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class AnalyseRepository {
    private static AnalyseRepository instance;

    private final ApiService api = RetrofitClient.getApi();
    private final MutableLiveData<List<Analyse>> historique =
            new MutableLiveData<>(new ArrayList<>());

    public static synchronized AnalyseRepository getInstance() {
        if (instance == null) {
            instance = new AnalyseRepository();
        }
        return instance;
    }

    public LiveData<List<Analyse>> getHistorique() {
        return historique;
    }

    public void analyser(String texte, Rappel<ReponseAnalyse> rappel) {
        analyser(texte, "en", rappel);
    }

    public void analyser(String texte, String langue, Rappel<ReponseAnalyse> rappel) {
        executer(api.analyser(new RequeteAnalyse(texte, langue)), resultat -> {
            if (resultat.etat == Resultat.Etat.SUCCES && resultat.donnees != null) {
                List<Analyse> liste = new ArrayList<>(historique.getValue());
                liste.add(0, new Analyse(texte, resultat.donnees));
                historique.setValue(liste);
            }
            rappel.surResultat(resultat);
        });
    }

    public void infosModele(Rappel<InfosModele> rappel) {
        executer(api.infosModele(), rappel);
    }

    public void verifierServeur(Rappel<EtatServeur> rappel) {
        executer(api.etatServeur(), rappel);
    }

    public void viderHistorique() {
        historique.setValue(new ArrayList<>());
    }

    private <T> void executer(Call<T> appel, Rappel<T> rappel) {
        appel.enqueue(new Callback<T>() {
            @Override
            public void onResponse(
                    @NonNull Call<T> call, @NonNull Response<T> response) {
                if (response.isSuccessful() && response.body() != null) {
                    rappel.surResultat(Resultat.succes(response.body()));
                } else if (response.isSuccessful()) {
                    rappel.surResultat(Resultat.erreur("R?ponse vide du serveur."));
                } else {
                    rappel.surResultat(Resultat.erreur(messageErreur(response)));
                }
            }

            @Override
            public void onFailure(@NonNull Call<T> call, @NonNull Throwable throwable) {
                String message = throwable.getClass().getSimpleName() + " : " + throwable.getMessage();
                Log.e("AnalyseRepository", "Echec reseau", throwable);
                rappel.surResultat(Resultat.erreur(message));
            }
        });
    }

    private String messageErreur(Response<?> response) {
        try {
            String corps = response.errorBody() != null
                    ? response.errorBody().string()
                    : "";
            return JsonParser.parseString(corps)
                    .getAsJsonObject()
                    .get("message")
                    .getAsString();
        } catch (Exception exception) {
            return "Erreur " + response.code();
        }
    }
}
