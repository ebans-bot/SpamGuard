package com.supptic.spamguard.network;
import com.supptic.spamguard.model.InfosModele; 
import com.supptic.spamguard.model.ReponseAnalyse; 
import retrofit2.Call; 
import retrofit2.http.Body; 
import retrofit2.http.GET; 
import retrofit2.http.POST;
public class ApiService {
    @POST("api/analyser") 
    Call<ReponseAnalyse> analyser(@Body RequeteAnalyse requete) {
        return null;
    } 
    @GET("api/modele")
    Call<InfosModele> infosModele() {
        return null;
    }
}
