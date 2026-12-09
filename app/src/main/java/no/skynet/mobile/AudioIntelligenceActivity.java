package no.skynet.mobile;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.media.AudioFormat;
import android.media.AudioRecord;
import android.media.MediaRecorder;
import android.os.Bundle;
import android.graphics.Color;
import android.widget.*;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import java.util.Locale;
import java.util.concurrent.atomic.AtomicBoolean;

public class AudioIntelligenceActivity extends Activity {
  private static final int MIC_REQUEST=8201, N=1024, RATE=16000;
  private final AtomicBoolean running=new AtomicBoolean(false);
  private TextView report;
  private Button toggle;
  private Thread worker;
  private AudioRecord recorder;
  private int dp(int n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
  @Override public void onCreate(Bundle b){
    super.onCreate(b);
    getWindow().setStatusBarColor(Color.rgb(5,12,22));
    getWindow().setNavigationBarColor(Color.rgb(5,12,22));
    LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(dp(16),dp(12),dp(16),dp(16));root.setBackgroundColor(Color.rgb(5,12,22));
    TextView title=new TextView(this);title.setText("SKYNET AUDIO INTELLIGENCE");title.setTextColor(Color.WHITE);title.setTextSize(22);root.addView(title);
    TextView intro=new TextView(this);intro.setText("Live mikrofonanalyse mens denne skjermen er åpen. Måler lydnivå, dominerende frekvens og spektral tyngde. Beskriver akustikk – ikke menneskers faktiske følelser. Ingen lyd lagres.");intro.setTextColor(Color.LTGRAY);root.addView(intro);
    report=new TextView(this);report.setTextColor(Color.rgb(120,255,155));report.setTextSize(16);report.setPadding(0,dp(20),0,dp(20));report.setText("Mikrofonen er AV.");root.addView(report);
    toggle=new Button(this);toggle.setText("Start lydanalyse");toggle.setOnClickListener(v->toggle());root.addView(toggle);
    Button back=new Button(this);back.setText("Tilbake");back.setOnClickListener(v->finish());root.addView(back);setContentView(root);
  }
  private void toggle(){
    if(running.get()){stopCapture();return;}
    if(ContextCompat.checkSelfPermission(this,Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED){
      ActivityCompat.requestPermissions(this,new String[]{Manifest.permission.RECORD_AUDIO},MIC_REQUEST);return;
    }
    startCapture();
  }
  @Override public void onRequestPermissionsResult(int code,String[] permissions,int[] grants){
    super.onRequestPermissionsResult(code,permissions,grants);
    if(code==MIC_REQUEST&&grants.length>0&&grants[0]==PackageManager.PERMISSION_GRANTED)startCapture();
    else report.setText("Mikrofontilgang avslått. Ingen analyse startet.");
  }
  private void startCapture(){
    int min=AudioRecord.getMinBufferSize(RATE,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT);
    if(min<=0){report.setText("Lydinngang støttes ikke på denne enheten.");return;}
    try{
      recorder=new AudioRecord(MediaRecorder.AudioSource.MIC,RATE,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT,Math.max(min,N*16));
      if(recorder.getState()!=AudioRecord.STATE_INITIALIZED){report.setText("Kunne ikke initialisere mikrofonen.");recorder.release();recorder=null;return;}
      recorder.startRecording();running.set(true);toggle.setText("Stopp lydanalyse");report.setText("Analyserer lyd lokalt …");
      worker=new Thread(this::analyzeLoop,"skynet-audio-analysis");worker.start();
    }catch(SecurityException e){report.setText("Mikrofontillatelse mangler.");stopCapture();}
    catch(Exception e){report.setText("Lydstart feilet: "+e.getClass().getSimpleName());stopCapture();}
  }
  private void analyzeLoop(){
    short[] samples=new short[N];
    while(running.get()){
      AudioRecord active=recorder;
      if(active==null)break;
      int count=active.read(samples,0,N);
      if(count==N){
        double sum=0;for(short s:samples){double x=s/32768.0;sum+=x*x;}
        double rms=Math.sqrt(sum/N);double db=20*Math.log10(Math.max(rms,1e-7));
        double[] spectrum=fftMetrics(samples);
        double peak=spectrum[0],centroid=spectrum[1];
        String character;
        if(db<-58)character="Svært stille bakgrunn";
        else if(peak<90)character="Lavfrekvent dominans";
        else if(peak>3000)character="Høyfrekvent dominans";
        else character="Mellomfrekvent lydinnhold";
        String line=String.format(Locale.ROOT,"LYDNIVÅ: %.1f dBFS\nDOMINERENDE FREKVENS: %.0f Hz\nSPEKTRAL TYNGDE: %.0f Hz\nAKUSTISK BESKRIVELSE: %s\n\nFrekvensområdet er begrenset av mikrofonen og samplingsraten (%d Hz). Dette er ikke RF-/radarskanning eller følelsesdeteksjon.",db,peak,centroid,character,RATE);
        runOnUiThread(()->{if(!isFinishing()&&running.get())report.setText(line);});
        try{Thread.sleep(150);}catch(InterruptedException stop){Thread.currentThread().interrupt();break;}
      } else if(count<0){break;}
    }
  }
  private double[] fftMetrics(short[] data){
    double max=0,weighted=0,total=0;int peakBin=1;int bins=N/2;
    for(int k=1;k<bins;k++){
      double re=0,im=0;
      for(int n=0;n<N;n++){double w=0.5-0.5*Math.cos(2*Math.PI*n/(N-1));double v=data[n]*w;double a=2*Math.PI*k*n/N;re+=v*Math.cos(a);im-=v*Math.sin(a);}
      double mag=Math.sqrt(re*re+im*im);double hz=(double)k*RATE/N;
      total+=mag;weighted+=hz*mag;if(mag>max){max=mag;peakBin=k;}
    }
    return new double[]{(double)peakBin*RATE/N,total==0?0:weighted/total};
  }
  private void stopCapture(){
    running.set(false);
    try{if(recorder!=null){recorder.stop();recorder.release();}}catch(Exception ignored){}
    recorder=null;
    if(toggle!=null)toggle.setText("Start lydanalyse");
    if(report!=null)report.setText("Mikrofonen er AV.");
  }
  @Override protected void onStop(){stopCapture();super.onStop();}
  @Override protected void onDestroy(){stopCapture();super.onDestroy();}
}
