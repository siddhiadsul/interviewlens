from video_analysis import analyze_video

result = analyze_video("video1.mp4")
print("Eye contact %:", result["eye_contact_percent"])
print("Timeline     :", result["timeline"])