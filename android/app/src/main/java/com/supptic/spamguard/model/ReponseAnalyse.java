package com.supptic.spamguard.model;

import com.google.gson.annotations.SerializedName;

public class ReponseAnalyse {
    private boolean spam;
    private String label;

    @SerializedName("langue_modele")
    private String langueModele;

    @SerializedName("probabilite_spam")
    private double probabiliteSpam;

    public boolean isSpam() {
        return spam;
    }

    public String getLabel() {
        return label;
    }

    public String getLangueModele() {
        return langueModele;
    }

    public double getProbabiliteSpam() {
        return probabiliteSpam;
    }

    /** Retourne la confiance dans le verdict, en pourcentage. */
    public int getConfiance() {
        double probabiliteVerdict = spam ? probabiliteSpam : 1 - probabiliteSpam;
        return (int) Math.round(probabiliteVerdict * 100);
    }
}
