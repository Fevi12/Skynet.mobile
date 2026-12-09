package no.skynet.mobile;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.net.Uri;
import android.os.Bundle;
import android.graphics.Color;
import android.view.View;
import android.widget.*;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class GlobalIntelligenceActivity extends Activity {
  private static final int LOCATION_REQUEST=8301;
  private LocationManager manager;
  private TextView status;
  private LocationListener listener;
  private Location latest;
  private int dp(int n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
  private Button button(String label,Runnable action){Button b=new Button(this);b.setText(label);b.setAllCaps(false);b.setOnClickListener(v->action.run());return b;}
  @Override public void onCreate(Bundle state){
    super.onCreate(state);
    getWindow().setStatusBarColor(Color.rgb(5,12,22));getWindow().setNavigationBarColor(Color.rgb(5,12,22));
    LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(dp(16),dp(14),dp(16),dp(18));root.setBackgroundColor(Color.rgb(5,12,22));
    TextView title=new TextView(this);title.setText("SKYNET GLOBAL INTELLIGENCE");title.setTextColor(Color.WHITE);title.setTextSize(22);root.addView(title);
    TextView desc=new TextView(this);desc.setText("GPS-posisjon hentes bare når du ber om det. Satellitt- og stjernekart åpnes som offentlige datakilder. Ingen skjult sporing.");desc.setTextColor(Color.LTGRAY);root.addView(desc);
    status=new TextView(this);status.setTextColor(Color.rgb(120,255,155));status.setTextSize(16);status.setPadding(0,dp(18),0,dp(18));status.setText("GPS ikke startet.");root.addView(status);
    root.addView(button("Hent posisjon én gang",this::requestLocation));
    root.addView(button("Åpne koordinat i kart",this::openMap));
    root.addView(button("Satellittbaner – CelesTrak",()->open("https://celestrak.org/")));
    root.addView(button("Satellittsporing – KeepTrack",()->open("https://keeptrack.space/")));
    root.addView(button("Stjernehimmel – Stellarium",()->open("https://stellarium-web.org/")));
    root.addView(button("NASA SkyView",()->open("https://skyview.gsfc.nasa.gov/current/cgi/titlepage.pl")));
    root.addView(button("1881 – offentlig nummer- og virksomhetsoppslag",()->open("https://www.1881.no/")));
    TextView caveat=new TextView(this);caveat.setTextColor(Color.LTGRAY);caveat.setPadding(0,dp(14),0,dp(10));caveat.setText("Satellittposisjoner beregnes fra publiserte baneelementer og er ikke en direkte satellittforbindelse. Stjerneidentifikasjon fra kamera krever astrometrisk bildebearbeiding; horoskop er en separat underholdningsfunksjon, ikke astronomisk måling. 1881s API krever avtale og godkjent tilgang.");root.addView(caveat);
    root.addView(button("Tilbake",this::finish));setContentView(root);
    manager=(LocationManager)getSystemService(LOCATION_SERVICE);
  }
  private void requestLocation(){
    if(ContextCompat.checkSelfPermission(this,Manifest.permission.ACCESS_FINE_LOCATION)!=PackageManager.PERMISSION_GRANTED &&
       ContextCompat.checkSelfPermission(this,Manifest.permission.ACCESS_COARSE_LOCATION)!=PackageManager.PERMISSION_GRANTED){
      ActivityCompat.requestPermissions(this,new String[]{Manifest.permission.ACCESS_FINE_LOCATION,Manifest.permission.ACCESS_COARSE_LOCATION},LOCATION_REQUEST);return;
    }
    try{
      Location best=null;
      if(manager.isProviderEnabled(LocationManager.GPS_PROVIDER))best=manager.getLastKnownLocation(LocationManager.GPS_PROVIDER);
      if(best==null)best=manager.getLastKnownLocation(LocationManager.NETWORK_PROVIDER);
      if(best!=null)show(best);
      status.setText((best==null?"Venter på GPS-fiks …\n":"Sist kjente posisjon – venter på ny fiks …\n")+ (best==null?"":""));
      listener=new LocationListener(){@Override public void onLocationChanged(Location l){latest=l;show(l);manager.removeUpdates(this);}};
      if(manager.isProviderEnabled(LocationManager.GPS_PROVIDER))manager.requestSingleUpdate(LocationManager.GPS_PROVIDER,listener,null);
      else manager.requestSingleUpdate(LocationManager.NETWORK_PROVIDER,listener,null);
    }catch(SecurityException e){status.setText("Posisjonstilgang mangler.");}
    catch(Exception e){status.setText("Kunne ikke hente posisjon: "+e.getClass().getSimpleName());}
  }
  private void show(Location l){
    latest=l;
    String s=String.format(Locale.ROOT,"LATITUDE: %.6f\nLONGITUDE: %.6f\nNØYAKTIGHET: ±%.0f meter\nHØYDE: %.1f meter\nTID: %s",l.getLatitude(),l.getLongitude(),l.getAccuracy(),l.hasAltitude()?l.getAltitude():0,new SimpleDateFormat("yyyy-MM-dd HH:mm:ss z",Locale.ROOT).format(new Date(l.getTime())));
    runOnUiThread(()->status.setText(s));
  }
  private void openMap(){if(latest==null){status.setText("Hent posisjon først.");return;}open("geo:"+latest.getLatitude()+","+latest.getLongitude()+"?q="+latest.getLatitude()+","+latest.getLongitude()+"(SKYNET)");}
  private void open(String url){try{startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));}catch(Exception e){status.setText("Kunne ikke åpne lenken.");}}
  @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] grants){super.onRequestPermissionsResult(request,permissions,grants);if(request==LOCATION_REQUEST){boolean ok=false;for(int g:grants)if(g==PackageManager.PERMISSION_GRANTED)ok=true;if(ok)requestLocation();else status.setText("Posisjonstillatelse avslått. Ingen GPS-data hentet.");}}
  @Override protected void onStop(){if(manager!=null&&listener!=null){try{manager.removeUpdates(listener);}catch(SecurityException ignored){}listener=null;}super.onStop();}
}
