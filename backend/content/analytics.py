def summarize_snapshots(snapshots):
    metrics = [snapshot.metrics for snapshot in snapshots]
    return {"total_posts": len(metrics), "total_views": sum(item.get("views", 0) for item in metrics), "total_engagement": sum(sum(item.get(key, 0) for key in ("likes", "comments", "shares")) for item in metrics), "data_available": bool(metrics)}
